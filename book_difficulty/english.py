"""English chapters -> per-sentence facts (see score.py for how they are used)."""
import contextlib
import re
import urllib.request
import warnings
from functools import cache
from pathlib import Path

from .predict import device

NAME_ENTS = {"PERSON", "GPE", "LOC", "ORG", "NORP", "FAC", "WORK_OF_ART", "EVENT"}
CONTENT_POS = {"NOUN", "VERB", "ADJ"}
CONTENT_LEX_POS = {"NOUN", "VERB", "ADJ", "ADV"}
NOUN_MOD_DEPS = {"amod", "compound", "prep", "acl", "relcl", "nummod"}
# linking words that spell out how ideas connect (Coh-Metrix "deep cohesion")
CONNECTIVES = {
    "because", "therefore", "however", "although", "though", "since", "thus", "hence", "consequently",
    "moreover", "furthermore", "nevertheless", "nonetheless", "so", "but", "then", "meanwhile", "unless",
    "whereas", "while", "if", "after", "before", "until", "finally", "also", "instead", "otherwise", "yet",
}
CHUNK_CHARS = 50_000   # spaCy needs bounded inputs
MAX_SENT_WORDS = 150   # longer sentences are sliced into bounded segments instead of dropped
UNKNOWN = 10**6        # rank for a word outside the frequency list
READABILITY_MODEL = "tareknaous/readabert-en"
READABILITY_SAMPLE = 600
READABILITY_BATCH = 32
VOWEL_RE = re.compile(r"[aeiouy]+", re.I)
SYL_DROP_RE = re.compile(r"(?:[^laeiouy]es|ed|[^laeiouy]e)$")

LEXICONS_DIR = Path(__file__).resolve().parent.parent / "data" / "lexicons"
CONC_FILE = LEXICONS_DIR / "brysbaert-concreteness.txt"
CONC_URL = "https://raw.githubusercontent.com/ArtsEngine/concreteness/master/Concreteness_ratings_Brysbaert_et_al_BRM.txt"
AOA_FILE = LEXICONS_DIR / "kuperman-aoa.txt"
AOA_URL = "https://raw.githubusercontent.com/tomasengelthaler/FeatureDistinctiveness/master/AoA_ratings_Kuperman_et_al_BRM.txt"
PREV_FILE = LEXICONS_DIR / "brysbaert-prevalence.csv"
PREV_URL = "https://raw.githubusercontent.com/skedwards88/word_lists/main/raw/brysbaert.txt"


@cache
def _nlp():
    import spacy
    return spacy.load("en_core_web_sm", disable=["textcat"])


@cache
def word_ranks() -> dict[str, int]:
    from wordfreq import top_n_list
    return {w: i + 1 for i, w in enumerate(top_n_list("en", 100_000))}


def _fetch_lexicon(path: Path, url: str) -> list[str]:
    """Read lines from a cached lexicon file, downloading atomically on first use."""
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        tmp = path.with_suffix(".tmp")
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=30) as r:
            tmp.write_bytes(r.read())
        tmp.replace(path)
    return path.read_text(encoding="utf-8", errors="ignore").splitlines()


@cache
def concreteness_norms() -> dict[str, float]:
    """Brysbaert et al. (2014) concreteness ratings (1 = abstract, 5 = concrete) for single words."""
    out: dict[str, float] = {}
    for line in _fetch_lexicon(CONC_FILE, CONC_URL)[1:]:
        cols = line.split("\t")
        if len(cols) >= 7 and cols[1] == "0":
            with contextlib.suppress(ValueError):
                out[cols[0].lower()] = float(cols[2])
    return out


@cache
def aoa_norms() -> dict[str, float]:
    """Kuperman et al. (2012) age-of-acquisition ratings in years."""
    out: dict[str, float] = {}
    for line in _fetch_lexicon(AOA_FILE, AOA_URL)[1:]:
        cols = line.split("\t")
        if len(cols) >= 5 and cols[4] not in ("NA", ""):
            with contextlib.suppress(ValueError):
                out[cols[0].lower()] = float(cols[4])
    return out


@cache
def prevalence_norms() -> dict[str, tuple[float, float]]:
    """Brysbaert et al. (2019) word prevalence: word -> (share knowing word, prevalence z-score)."""
    out: dict[str, tuple[float, float]] = {}
    for line in _fetch_lexicon(PREV_FILE, PREV_URL):  # no header row
        cols = line.split(",")
        if len(cols) >= 4:
            with contextlib.suppress(ValueError):
                out[cols[0].lower()] = (float(cols[1]), float(cols[3]))
    return out


@cache
def common_words() -> frozenset[str]:
    """Ordinary English words known by >=70% of speakers (keeps ALL-CAPS/title-case nouns out of NER drops)."""
    return frozenset(w for w, (pk, _) in prevalence_norms().items() if pk >= 0.70)


@cache
def _readability_model():
    """ReadABERT CEFR sentence classifier (expected 1-6 level, Apache-2.0)."""
    import torch
    from transformers import AutoModelForSequenceClassification, AutoTokenizer
    from transformers.utils import logging
    logging.set_verbosity_error()
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        tok = AutoTokenizer.from_pretrained(READABILITY_MODEL)
        model = AutoModelForSequenceClassification.from_pretrained(READABILITY_MODEL).eval().to(device())
    torch.set_grad_enabled(False)
    return tok, model


def _chunks(text: str):
    buf = ""
    for para in re.split(r"\n\s*\n", text):
        para = " ".join(para.split())
        if not para:
            continue
        if len(buf) + len(para) > CHUNK_CHARS and buf:
            yield buf
            buf = ""
        buf += para + "\n\n"
    if buf:
        yield buf


def _depth(span) -> int:
    deepest = 0
    for tok in span:
        d, t = 0, tok
        while t.head.i != t.i and d < 40:  # spaCy makes a new Token object on each access, so compare indexes
            t, d = t.head, d + 1
        deepest = max(deepest, d)
    return deepest


def _syllables(word: str) -> int:
    """Heuristic English syllable count from vowel groups."""
    w = word.lower()
    if len(w) <= 3:
        return 1
    w = SYL_DROP_RE.sub("", w)
    if w.startswith("y"):
        w = w[1:]
    return max(1, len(VOWEL_RE.findall(w)))


def _is_vocab_name(tok, common: frozenset[str]) -> bool:
    if tok.ent_type_ in NAME_ENTS:
        return not (tok.text.isupper() and tok.lower_ in common)
    return tok.pos_ == "PROPN" and tok.lower_ not in common


def _is_lm_person(tok, common: frozenset[str]) -> bool:
    return (tok.ent_type_ == "PERSON" and tok.text not in ("'s", "’s")
            and not (tok.text.isupper() and tok.lower_ in common))


def _lm_text(span, common: frozenset[str]) -> str:
    """Replace contiguous PERSON spans with 'Tom' once (keeps non-person words and possessives intact)."""
    tokens = list(span)
    parts, i = [], 0
    while i < len(tokens):
        if _is_lm_person(tokens[i], common):
            j = i + 1
            while j < len(tokens) and _is_lm_person(tokens[j], common) and tokens[j].ent_iob_ != "B":
                j += 1
            parts.append("Tom" + tokens[j - 1].whitespace_)
            i = j
        else:
            parts.append(tokens[i].text + tokens[i].whitespace_)
            i += 1
    return "".join(parts)


def _lookup(table: dict, lem: str, lower: str):
    return table[lem] if lem in table else table.get(lower)


def _add_readability(sents: list[dict]) -> None:
    """ReadABERT expected CEFR level (1-6) on an evenly spread sample of sentences."""
    import torch
    candidates = [s for s in sents if s["n"] >= 3 and s["text"].strip()]
    if not candidates:
        return
    step = max(1, len(candidates) // READABILITY_SAMPLE)
    sample = candidates[::step][:READABILITY_SAMPLE]
    tok, model = _readability_model()
    dev = device()
    preds = []
    with torch.inference_mode():
        for i in range(0, len(sample), READABILITY_BATCH):
            batch = [s["text"] for s in sample[i:i + READABILITY_BATCH]]
            enc = tok(batch, padding=True, truncation=True, max_length=256, return_tensors="pt").to(dev)
            probs = torch.softmax(model(**enc).logits, dim=-1)
            levels = torch.arange(1, probs.shape[-1] + 1, device=probs.device, dtype=probs.dtype)
            preds.extend((probs @ levels).float().cpu().tolist())
    for s, val in zip(sample, preds):
        s["readabert"] = float(val)


def sentences(chapters: list[tuple[str, str]]) -> list[dict]:
    from wordfreq import zipf_frequency
    ranks = word_ranks()
    conc_map = concreteness_norms()
    aoa_map = aoa_norms()
    prev_map = prevalence_norms()
    common = common_words()
    jobs = [(chunk, ch) for ch, (_, text) in enumerate(chapters) for chunk in _chunks(text)]
    out = []
    for doc, ch in _nlp().pipe(jobs, batch_size=4, as_tuples=True):
        for sent in doc.sents:
            words = [t for t in sent if t.is_alpha]
            if not words:
                continue
            for i in range(0, len(words), MAX_SENT_WORDS):
                seg_words = words[i:i + MAX_SENT_WORDS]
                start = sent.start if i == 0 else seg_words[0].i
                end = sent.end if i + MAX_SENT_WORDS >= len(words) else seg_words[-1].i + 1
                span = doc[start:end]
                kept = [t for t in seg_words if not _is_vocab_name(t, common)]
                lemmas = [t.lemma_.lower() for t in kept]
                zipf_cont, aoa_vals, conc_vals = [], [], []
                n_content = prev_hard = poly3 = n_nouns = noun_mods = 0
                for t in seg_words:
                    if t.pos_ == "NOUN":
                        n_nouns += 1
                        noun_mods += sum(1 for c in t.children if c.dep_ in NOUN_MOD_DEPS)
                for lem, t in zip(lemmas, kept):
                    lo = t.lower_
                    if _syllables(lo) >= 3:
                        poly3 += 1
                    if t.pos_ in CONTENT_LEX_POS and not t.is_stop:
                        n_content += 1
                        zipf_cont.append(max(zipf_frequency(lem, "en"), zipf_frequency(lo, "en")))
                        cv = _lookup(conc_map, lem, lo)
                        if cv is not None:
                            conc_vals.append(cv)
                        av = _lookup(aoa_map, lem, lo)
                        if av is not None:
                            aoa_vals.append(av)
                        pv = _lookup(prev_map, lem, lo)
                        if pv is None or pv[0] < 0.90:
                            prev_hard += 1
                out.append({
                    "ch": ch,
                    "text": _lm_text(span, common),
                    "n": len(seg_words),
                    "depth": _depth(span),
                    "lemmas": lemmas,
                    # wordfreq ranks word forms, and spaCy lemmas are sometimes off ("senses" -> "sens"),
                    # so a word counts as common if either its lemma or its written form is
                    "ranks": [min(ranks.get(lem, UNKNOWN), ranks.get(t.lower_, UNKNOWN)) for lem, t in zip(lemmas, kept)],
                    "content": {lem for lem, t in zip(lemmas, kept) if t.pos_ in CONTENT_POS},
                    "conn": sum(t.lower_ in CONNECTIVES for t in seg_words),
                    "n_kept": len(kept),
                    "poly3": poly3,
                    "n_content": n_content,
                    "zipf_cont": zipf_cont,
                    "aoa": aoa_vals,
                    "conc": conc_vals,
                    "prev_hard": prev_hard,
                    "n_nouns": n_nouns,
                    "noun_mods": noun_mods,
                    "passive": int(any(t.dep_ in ("nsubjpass", "auxpass") for t in seg_words)),
                    "readabert": None,
                })
    _add_readability(out)
    return out
