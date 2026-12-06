"""Arabic chapters -> per-sentence facts, using CAMeL Tools (morphology, dialect) and Stanza (parsing).

Every count works on lemmas and clitic-split words, because one written Arabic word can be a whole
phrase (وبالكتاب = "and with the book"); see doc/research/difficulty-dimensions.md, section 5.
"""
import re
import urllib.request
import warnings
from functools import cache
from pathlib import Path

MAX_SENT_WORDS = 80     # a safety cap: a "sentence" the segmenter leaves longer than this is cut into pieces
DIALECT_WINDOW = 5      # sentences per dialect-ID call
PARSE_SAMPLE = 400      # Stanza is slow (~135 sentences/s), so parse a spread-out sample
UNKNOWN = 10**6
# SAMER readability lexicon (Al Khalil, Habash & Jiang 2020): 26k lemmas, each rated 1-5 by three people.
# Downloaded on first use from CAMeL Lab's MIT-licensed repo; NYU's own page lists it as research-only,
# so it stays in data/ (not in git).
SAMER_FILE = Path(__file__).resolve().parent.parent / "data" / "lexicons" / "SAMER-Readability-Lexicon.tsv"
SAMER_URL = ("https://raw.githubusercontent.com/CAMeL-Lab/samer-arabic-readability/main/"
             "data/lexicon/SAMER-Readability-Lexicon.tsv")
HARAKAT = re.compile("[ً-ِْ]")         # short vowels, tanwin, sukun (not shadda)
DIACRITICS = re.compile("[ً-ْٰـ]")  # all marks plus tatweel
FINAL_MARKS = re.compile("[ً-ْ]+$")
ARABIC_WORD = re.compile("[ء-ي]+")
CONTENT_POS = {"noun", "verb", "adj"}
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
def _dialect_model():
    from camel_tools.dialectid import DIDModel26
    return DIDModel26.pretrained()


@cache
def _parser():
    import stanza
    stanza.download("ar", processors="tokenize,mwt,pos,lemma,depparse", verbose=False)
    return stanza.Pipeline("ar", processors="tokenize,mwt,pos,lemma,depparse", verbose=False,
                           tokenize_pretokenized=True)


@cache
def word_ranks() -> dict[str, int]:
    from wordfreq import top_n_list
    return {w: i + 1 for i, w in enumerate(top_n_list("ar", 100_000))}


def dediac(word: str) -> str:
    return DIACRITICS.sub("", word)


@cache
def samer_levels() -> dict[str, int]:
    """Lemma -> SAMER level 1-5, keyed "lemma#pos" (voweled and bare) and bare lemma alone (its easiest reading)."""
    if not SAMER_FILE.exists():
        SAMER_FILE.parent.mkdir(parents=True, exist_ok=True)
        urllib.request.urlretrieve(SAMER_URL, SAMER_FILE)
    levels = {}
    for line in SAMER_FILE.read_text(encoding="utf-8").splitlines()[1:]:
        cols = line.split("\t")
        lemma, _, pos = cols[3].partition("#")
        level = int(cols[-1])
        for key in (f"{lemma}#{pos}", f"{dediac(lemma)}#{pos}"):
            levels.setdefault(key, level)
        levels[dediac(lemma)] = min(level, levels.get(dediac(lemma), 9))
    return levels


def _samer_level(lex: str, pos: str) -> int | None:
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


def sentences(chapters: list[tuple[str, str]]) -> list[dict]:
    mle, _ = _tools()
    ranks = word_ranks()
    samer_levels()  # load (or download) once, before the loop
    out = []
    for ch, raw_words in _split(chapters):
        # keep only the Arabic letters (and marks) of each word: drops attached punctuation and digits
        cleaned = ["".join(ARABIC_WORD.findall(w)) if not HARAKAT.search(w) else
                   re.sub(r"[^ء-ْٰ]", "", w) for w in raw_words]
        words = [dediac(w) for w in cleaned]
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            analyses = [d.analyses[0].analysis if d.analyses else {} for d in mle.disambiguate(words)]
        # names swapped for a common one before the language model sees the text (see english.py)
        lm_words = ["أحمد" if a.get("pos") == "noun_prop" else w for w, a in zip(words, analyses)]
        lemmas, rank_list, content, samer = [], [], set(), []
        clitics = bplural = ambig = voweled = 0
        for raw, word, a in zip(cleaned, words, analyses):
            pos = a.get("pos", "")
            lex = dediac(a.get("lex", word))
            if pos == "noun_prop":  # names don't count as vocabulary
                continue
            stem = dediac(a.get("d3tok", word).split()[-1]) if a.get("d3tok") else word
            stem = stem.replace("+", "").replace("_", "")
            lemmas.append(lex)
            level = _samer_level(a.get("lex", word), pos)
            if level:
                samer.append(level)
            rank_list.append(min(ranks.get(word, UNKNOWN), ranks.get(lex, UNKNOWN), ranks.get(stem, UNKNOWN)))
            if pos in CONTENT_POS:
                content.add(lex)
            clitics += sum(a.get(k, "0") not in ("0", "na", "") for k in ("prc3", "prc2", "prc1", "prc0", "enc0"))
            bplural += a.get("num") == "p" and a.get("form_num") == "s"
            if HARAKAT.search(raw):
                voweled += 1
            elif pos in CONTENT_POS and _readings(word) > 1:  # function words are never a real stumble
                ambig += 1
        out.append({
            "ch": ch,
            "text": " ".join(lm_words),
            "words": words,
            "n": len(words),
            "depth": None,
            "lemmas": lemmas,
            "ranks": rank_list,
            "samer": samer,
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
    for s in out:
        del s["words"]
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
