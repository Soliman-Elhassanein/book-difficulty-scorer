"""Arabic chapters -> per-sentence facts, using CAMeL Tools (morphology, dialect) and Stanza (parsing).

Every count works on lemmas and clitic-split words, because one written Arabic word can be a whole
phrase (وبالكتاب = "and with the book"); see doc/research/difficulty-dimensions.md, section 5.
"""
import io
import math
import re
import statistics
import urllib.request
import warnings
import zipfile
from functools import cache
from pathlib import Path

from .predict import device

MAX_SENT_WORDS = 80     # a safety cap: a "sentence" the segmenter leaves longer than this is cut into pieces
DIALECT_WINDOW = 5      # sentences per dialect-ID call
PARSE_SAMPLE = 400      # Stanza is slow (~135 sentences/s), so parse a spread-out sample
READABILITY_SAMPLE = 600
READABILITY_BATCH = 32
BAREC_MODEL = "CAMeL-Lab/readability-arabertv2-d3tok-reg"
UNKNOWN = 10**6
# SAMER readability lexicon (Al Khalil, Habash & Jiang 2020): 26k lemmas, each rated 1-5 by three people.
# Downloaded on first use from CAMeL Lab's MIT-licensed repo; NYU's own page lists it as research-only,
# so it stays in data/ (not in git).
SAMER_FILE = Path(__file__).resolve().parent.parent / "data" / "lexicons" / "SAMER-Readability-Lexicon.tsv"
SAMER_URL = ("https://raw.githubusercontent.com/CAMeL-Lab/samer-arabic-readability/main/"
             "data/lexicon/SAMER-Readability-Lexicon.tsv")
CA_MSA_FILE = Path(__file__).resolve().parent.parent / "data" / "lexicons" / "ca_msa_llr.tsv"
CA_FREQ_URL = "https://github.com/CAMeL-Lab/Camel_Arabic_Frequency_Lists/releases/download/v1.0/CA_freq_lists.tsv.zip"
MSA_FREQ_URL = "https://github.com/CAMeL-Lab/Camel_Arabic_Frequency_Lists/releases/download/v1.0/MSA_freq_lists.tsv.zip"
FREQ_TOP = 150_000
LLR_CAP = 5.0
HARAKAT = re.compile("[ً-ِْ]")            # short vowels, tanwin, sukun (not shadda)
DIACRITICS = re.compile(r"[\u064b-\u065f\u0670\u0640]")  # all marks, superscript alef, tatweel
FINAL_MARKS = re.compile("[ً-ْ]+$")
ARABIC_WORD = re.compile("[ء-يٱ]+")
CONTENT_POS = {"noun", "verb", "adj"}
KEEP_PROP_IN_LM = {
    "الله", "لله", "بالله", "والله", "تالله", "بن", "ابن", "أبو", "أبي", "عبد", "الرحمن", "الرحيم", "القرآن",
}
CONNECTIVES = {
    "لأن", "لان", "لذلك", "لذا", "لكن", "ولكن", "ثم", "إذن", "اذن", "إذا", "اذا", "لو", "بينما", "رغم",
    "برغم", "حيث", "كما", "أيضا", "ايضا", "بالتالي", "عندما", "حين", "حتى", "قبل", "بعد", "إلا", "الا",
    "لكي", "كي", "بل", "أما", "اما", "إنما", "انما", "لما", "كأن", "مع", "إذ",
}


@cache
def _tools():
    from camel_tools.disambig.mle import MLEDisambiguator
    from camel_tools.morphology.analyzer import Analyzer
    from camel_tools.morphology.database import MorphologyDB
    return MLEDisambiguator.pretrained(), Analyzer(MorphologyDB.builtin_db())


@cache
def _bert_disambiguator():
    """Context-aware CAMeL BERT disambiguator on GPU (or None if its camel_data pack is not installed)."""
    import torch
    from camel_tools.disambig.bert import BERTUnfactoredDisambiguator
    try:
        return BERTUnfactoredDisambiguator.pretrained("msa", use_gpu=torch.cuda.is_available(), batch_size=32)
    except (LookupError, FileNotFoundError, OSError):
        return None


@cache
def _readability_model():
    """BAREC sentence readability regressor (AraBERTv2 on D3Tok; MIT licence)."""
    import torch
    from transformers import AutoModelForSequenceClassification, AutoTokenizer
    from transformers.utils import logging
    logging.set_verbosity_error()
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        tok = AutoTokenizer.from_pretrained(BAREC_MODEL)
        model = AutoModelForSequenceClassification.from_pretrained(BAREC_MODEL).eval().to(device())
    torch.set_grad_enabled(False)
    return tok, model


@cache
def _dialect_model():
    from camel_tools.dialectid import DIDModel26
    return DIDModel26.pretrained()


@cache
def _parser():
    import stanza
    stanza.download("ar", processors="tokenize,mwt,pos,lemma,depparse", verbose=False)
    return stanza.Pipeline("ar", processors="tokenize,mwt,pos,lemma,depparse", verbose=False,
                           tokenize_pretokenized=True, depparse_batch_size=400)


@cache
def word_ranks() -> dict[str, int]:
    from wordfreq import top_n_list
    return {w: i + 1 for i, w in enumerate(top_n_list("ar", 100_000))}


def dediac(word: str) -> str:
    return DIACRITICS.sub("", word).replace("ٱ", "ا")


def _read_freq_zip(zip_path: Path) -> tuple[dict[str, int], int]:
    """Stream top FREQ_TOP word frequencies and exact corpus token sum from a CAMeL frequency zip."""
    counts: dict[str, int] = {}
    total = 0
    with zipfile.ZipFile(zip_path) as z:
        name = next(n for n in z.namelist() if n.endswith(".tsv"))
        with io.TextIOWrapper(z.open(name), encoding="utf-8") as f:
            for line in f:
                word, _, raw_count = line.rstrip("\n").partition("\t")
                if not raw_count:
                    continue
                cnt = int(raw_count)
                total += cnt
                if len(counts) < FREQ_TOP:
                    counts[word] = counts.get(word, 0) + cnt
    return counts, total


@cache
def ca_msa_llr() -> dict[str, float]:
    """Log-likelihood ratio log P(w|CA) - log P(w|MSA) per word, built from CAMeL frequency lists (CC BY-SA 4.0)."""
    if not CA_MSA_FILE.exists():
        CA_MSA_FILE.parent.mkdir(parents=True, exist_ok=True)
        ca_zip = CA_MSA_FILE.with_name(".ca_freq.tsv.zip")
        msa_zip = CA_MSA_FILE.with_name(".msa_freq.tsv.zip")
        try:
            urllib.request.urlretrieve(CA_FREQ_URL, ca_zip)
            urllib.request.urlretrieve(MSA_FREQ_URL, msa_zip)
            ca, total_ca = _read_freq_zip(ca_zip)
            msa, total_msa = _read_freq_zip(msa_zip)
        finally:
            ca_zip.unlink(missing_ok=True)
            msa_zip.unlink(missing_ok=True)
        tmp = CA_MSA_FILE.with_suffix(".tmp")
        with tmp.open("w", encoding="utf-8") as f:
            for w in sorted(set(ca) | set(msa)):
                llr = math.log((ca.get(w, 0) + 1.0) / total_ca) - math.log((msa.get(w, 0) + 1.0) / total_msa)
                llr = max(-LLR_CAP, min(LLR_CAP, llr))
                f.write(f"{w}\t{llr:.3f}\n")
        tmp.replace(CA_MSA_FILE)
    table = {}
    for line in CA_MSA_FILE.read_text(encoding="utf-8").splitlines():
        w, _, val = line.partition("\t")
        if val:
            table[w] = float(val)
    return table


@cache
def samer_levels() -> dict[str, float]:
    """Lemma -> unrounded 3-rater SAMER level (1-5), keyed "lemma#pos" (voweled and bare) and bare lemma."""
    if not SAMER_FILE.exists():
        SAMER_FILE.parent.mkdir(parents=True, exist_ok=True)
        urllib.request.urlretrieve(SAMER_URL, SAMER_FILE)
    levels: dict[str, float] = {}
    for line in SAMER_FILE.read_text(encoding="utf-8").splitlines()[1:]:
        cols = line.split("\t")
        lemma, _, pos = cols[3].partition("#")
        raters = [int(c) for c in cols[5:8] if c.isdigit()]
        level = statistics.fmean(raters) if raters else float(cols[-1])
        for key in (f"{lemma}#{pos}", f"{dediac(lemma)}#{pos}"):
            levels.setdefault(key, level)
        levels[dediac(lemma)] = min(level, levels.get(dediac(lemma), 9.0))
    return levels


def _samer_level(lex: str, pos: str) -> float | None:
    levels = samer_levels()
    return levels.get(f"{lex}#{pos}") or levels.get(f"{dediac(lex)}#{pos}") or levels.get(dediac(lex))


@cache
def _readings(word: str) -> int:
    """How many different ways an unvoweled word can be read, ignoring case endings."""
    _, analyzer = _tools()
    return len({FINAL_MARKS.sub("", a["diac"]) for a in analyzer.analyze(word) if a.get("pos") != "punc"}) or 1


def _split(chapters):
    """Sentences found by ARASEG's segmenter (segment.py), not by full stops and line breaks: classical
    prose is often unpunctuated and verse is set one half-line per line."""
    from . import segment
    for ch, (_, text) in enumerate(chapters):
        for piece in segment.split(text):
            raw_words = [w for w in piece if ARABIC_WORD.search(dediac(w))]
            for i in range(0, len(raw_words), MAX_SENT_WORDS):
                chunk = raw_words[i:i + MAX_SENT_WORDS]
                if chunk:
                    yield ch, chunk


def _connective(word: str) -> bool:
    return word in CONNECTIVES or (word[:1] in "وف" and word[1:] in CONNECTIVES)


def _disambiguate_all(word_lists: list[list[str]]) -> tuple[list[list[dict]], list[list[dict]], bool]:
    """Return (primary_analyses, mle_analyses, used_bert). Batched at 32 sents to avoid camel_tools cat shape bug."""
    mle, _ = _tools()
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        mle_all = [[d.analyses[0].analysis if d.analyses else {} for d in mle.disambiguate(ws)] for ws in word_lists]
    bert = _bert_disambiguator()
    if bert is None or not word_lists:
        return mle_all, mle_all, False
    bert_all = []
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        for i in range(0, len(word_lists), 32):
            for sent in bert.disambiguate_sentences(word_lists[i:i + 32]):
                bert_all.append([d.analyses[0].analysis if d.analyses else {} for d in sent])
    return bert_all, mle_all, True


def sentences(chapters: list[tuple[str, str]]) -> list[dict]:
    ranks = word_ranks()
    samer_levels()  # load (or download) once, before the loop
    llr_map = ca_msa_llr()
    raw_sents = []
    for ch, raw_words in _split(chapters):
        # keep only the Arabic letters (and marks) of each word for morphology; keep raw_words for LM punctuation
        pairs = []
        for raw_tok in raw_words:
            clean = ("".join(ARABIC_WORD.findall(raw_tok)) if not HARAKAT.search(raw_tok)
                     else re.sub(r"[^ء-ْٰٱ]", "", raw_tok))
            bare = dediac(clean)
            if bare:
                pairs.append((raw_tok, clean, bare))
        if pairs:
            raw_sents.append((ch, [p[0] for p in pairs], [p[1] for p in pairs], [p[2] for p in pairs]))

    primary_all, mle_all, bert_active = _disambiguate_all([s[3] for s in raw_sents])
    out = []
    for (ch, raw_toks, cleaned, words), analyses, mle_analyses in zip(raw_sents, primary_all, mle_all):
        # names swapped for a common one before the language model sees the text, keeping attached punctuation
        lm_words, d3tok_words = [], []
        lemmas, rank_list, content, samer = [], [], set(), []
        clitics = bplural = ambig = voweled = n_content = samer_hard = ca_n = 0
        ca_sum = 0.0
        for raw_tok, raw_clean, word, a, a_mle in zip(raw_toks, cleaned, words, analyses, mle_analyses):
            pos = a.get("pos", "")
            is_backoff = (a.get("source") == "backoff") or not a
            is_prop = (pos == "noun_prop") and not is_backoff
            tok_dediac = dediac(raw_tok)
            if is_prop and word not in KEEP_PROP_IN_LM:
                lm_words.append(ARABIC_WORD.sub("أحمد", tok_dediac, count=1))
            else:
                lm_words.append(tok_dediac)
            d3 = dediac(a.get("d3tok", word)).replace("_", " ") if a.get("d3tok") else word
            d3tok_words.append(d3)
            if is_prop:  # true names don't count as vocabulary
                continue
            lex = dediac(a.get("lex", word))
            stem = dediac(a.get("d3tok", word).split()[-1]).replace("+", "").replace("_", "") if a.get("d3tok") else word
            lemmas.append(lex)
            rank_list.append(min(ranks.get(word, UNKNOWN), ranks.get(lex, UNKNOWN), ranks.get(stem, UNKNOWN)))
            if word in llr_map:
                ca_sum += llr_map[word]
                ca_n += 1
            is_content = (pos in CONTENT_POS) or is_backoff
            if is_content:
                n_content += 1
                content.add(lex)
                level = None if is_backoff else _samer_level(a.get("lex", word), pos)
                if level is not None:
                    samer.append(level)
                    if level >= 3.5:
                        samer_hard += 1
                else:
                    samer_hard += 1
            clitics += sum(a.get(k, "0") not in ("0", "na", "") for k in ("prc3", "prc2", "prc1", "prc0", "enc0"))
            bplural += a.get("num") == "p" and a.get("form_num") == "s"
            if HARAKAT.search(raw_clean):
                voweled += 1
            elif is_content:  # function words are never a real stumble
                if bert_active:
                    b_diac = FINAL_MARKS.sub("", a.get("diac", ""))
                    m_diac = FINAL_MARKS.sub("", a_mle.get("diac", ""))
                    if is_backoff or (b_diac and m_diac and b_diac != m_diac):
                        ambig += 1
                elif is_backoff or _readings(word) > 1:
                    ambig += 1
        out.append({
            "ch": ch,
            "text": " ".join(lm_words),
            "words": words,
            "d3tok": " ".join(d3tok_words),
            "n": len(words),
            "n_content": n_content,
            "depth": None,
            "barec": None,
            "lemmas": lemmas,
            "ranks": rank_list,
            "samer": samer,
            "samer_hard": samer_hard,
            "ca_sum": ca_sum,
            "ca_n": ca_n,
            "content": content,
            "conn": sum(_connective(w) for w in words),
            "clitics": clitics,
            "bplural": bplural,
            "ambig": ambig,
            "voweled": voweled,
            "dialect": None,
        })
    _add_dialect(out)
    _add_depth(out)
    _add_readability(out)
    for s in out:
        del s["words"], s["d3tok"]
    return out


def _add_dialect(sents: list[dict]) -> None:
    """Mark sentences as MSA or dialect, judged in windows of 5 sentences.

    The dialect model is unreliable on one short sentence (it sends plain MSA to Gulf cities), but on
    5-sentence windows it scored BAREC's Wikipedia and Hindawi text 0% dialect and its songs 94%.
    """
    windows = [sents[i:i + DIALECT_WINDOW] for i in range(0, len(sents), DIALECT_WINDOW)]
    windows = [w for w in windows if sum(s["n"] for s in w) >= 10]
    if not windows:
        return
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        preds = _dialect_model().predict([" ".join(s["text"] for s in w) for w in windows])
    for w, p in zip(windows, preds):
        for s in w:
            s["dialect"] = p.top != "MSA"


def _add_depth(sents: list[dict]) -> None:
    """Parse-tree depth for an evenly spread sample of sentences (the rest stay None)."""
    candidates = [s for s in sents if s["n"] >= 3]
    if not candidates:
        return
    step = max(1, len(candidates) // PARSE_SAMPLE)
    sample = candidates[::step][:PARSE_SAMPLE]
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        doc = _parser()([s["words"] for s in sample])
    for s, parsed in zip(sample, doc.sentences):
        heads = {w.id: w.head for w in parsed.words}
        deepest = 0
        for w in parsed.words:
            d, h = 0, w.id
            while heads.get(h, 0) != 0 and d < 100:
                h, d = heads[h], d + 1
            deepest = max(deepest, d)
        s["depth"] = deepest


def _add_readability(sents: list[dict]) -> None:
    """BAREC AraBERTv2-D3Tok sentence readability (1-19 scale) on an evenly spread sample."""
    import torch
    candidates = [s for s in sents if s["n"] >= 3 and s.get("d3tok")]
    if not candidates:
        return
    step = max(1, len(candidates) // READABILITY_SAMPLE)
    sample = candidates[::step][:READABILITY_SAMPLE]
    tok, model = _readability_model()
    dev = device()
    preds = []
    with torch.inference_mode():
        for i in range(0, len(sample), READABILITY_BATCH):
            batch = [s["d3tok"] for s in sample[i:i + READABILITY_BATCH]]
            enc = tok(batch, padding=True, truncation=True, max_length=256, return_tensors="pt").to(dev)
            out = model(**enc).logits.squeeze(-1).float().cpu().tolist()
            preds.extend([out] if isinstance(out, float) else out)
    for s, val in zip(sample, preds):
        s["barec"] = float(val)
