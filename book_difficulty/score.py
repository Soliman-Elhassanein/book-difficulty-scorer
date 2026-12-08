"""Sentence facts -> raw measures -> 0-100 dimension scores -> one book difficulty.

Which measures feed which dimension, and why, is in doc/research/difficulty-dimensions.md.
The anchors (raw value that maps to 0 and to 100; reversed when a measure gets easier as it rises)
and the dimension weights live in weights.json, written by `python -m book_difficulty.calibrate`.
"""
import bisect
import json
import math
import statistics
from functools import cache
from pathlib import Path

VERSION = {"en": 7, "ar": 8}  # per language; bump when its scoring changes, so saved scores are redone
WEIGHTS_FILE = Path(__file__).with_name("weights.json")
COVERAGE_SIZES = [1000, 2000, 3000, 5000, 8000, 12000, 20000, 30000, 50000, 100000]
PART_WORDS = 3000         # fixed-size parts when a book has no chapter headings
MIN_SECTION_WORDS = 1500  # shorter chapters are scored together with the next one
LENGTH_WEIGHT = 0.05      # default length weight when a calibration has none (passages alone cannot fit it)
LOG_MEASURES = {"n95", "words"}

# dimension -> the measures averaged into it
DIMENSIONS = {
    "vocabulary": ["n95"],                   # words you must know to cover 95% of the text (English)
    "variety": ["mtld"],                     # length-stable word variety
    "syntax": ["sentence_len", "depth"],     # words per sentence, parse-tree depth
    "cohesion": ["overlap", "conn"],         # sentences sharing content words; linking words
    "predictability": ["bits"],              # language-model surprise per word
    "morphology": ["clitics", "bplural"],    # Arabic: clitics per word, broken plurals
    "tashkeel": ["ambig"],                   # Arabic: unvoweled words with several readings
    "register": ["dialect"],                 # Arabic: share of text not in MSA
    "length": ["words"],
}
# English (v8 calibration on): every measure is its own scored component with its own weight, so averaging
# can't hide which one makes a book hard. EN_GROUPS keeps the former dimensions as display headings only.
EN_GROUPS = {
    "vocabulary": ["zipf_cont", "poly_3syl", "prev_hard"],
    "word_load": ["aoa", "aoa_p90", "abstract"],
    "syntax": ["sentence_len", "sent_len_p90", "depth", "noun_mods", "passive"],
    "readability": ["readabert", "readabert_p90"],
    "predictability": ["bits"],
    "variety": ["mtld"],
    "cohesion": ["overlap", "conn"],
}
EN_COMPONENTS = [m for ms in EN_GROUPS.values() for m in ms]
NEURAL = {"readability", "readabert", "readabert_p90"}  # neural-model parts, capped in calibration
# Arabic keeps dimensions: content-word SAMER + hard-word share for vocabulary, sent_len_p90 for syntax,
# max(dialect, classical) for register, and BAREC for readability.
LANG_DIMENSIONS = {
    "en": {**{m: [m] for m in EN_COMPONENTS}, "length": ["words"]},
    "en_groups": {**EN_GROUPS, "length": ["words"]},  # the v7 dimensions, for scoring under an old calibration
    "ar": {
        **DIMENSIONS,
        "vocabulary": ["samer", "samer_hard"],
        "syntax": ["sentence_len", "sent_len_p90", "depth"],
        "register": ["dialect", "classical"],
        "readability": ["barec", "barec_p90"],
    },
}


def dimension_measures(lang: str) -> dict:
    return LANG_DIMENSIONS.get(lang, DIMENSIONS)


@cache
def config(lang: str) -> dict:
    if not WEIGHTS_FILE.exists():
        raise ValueError("weights.json is missing; run: uv run python -m book_difficulty.calibrate")
    data = json.loads(WEIGHTS_FILE.read_text(encoding="utf-8"))
    if lang not in data:
        raise ValueError(f"no calibration for language {lang!r} in weights.json")
    return data[lang]


def mtld(words: list[str], threshold: float = 0.72) -> float:
    """Length-stable lexical variety (McCarthy & Jarvis 2010), mean of forward and backward passes."""
    def one_pass(seq):
        factors, types, count = 0.0, set(), 0
        for w in seq:
            types.add(w)
            count += 1
            if len(types) / count <= threshold:
                factors, types, count = factors + 1, set(), 0
        if count:
            factors += (1 - len(types) / count) / (1 - threshold)
        return len(seq) / factors if factors else float(len(seq))
    return (one_pass(words) + one_pass(words[::-1])) / 2 if words else 0.0


def _mean(values) -> float | None:
    values = [v for v in values if v is not None and not (isinstance(v, float) and math.isnan(v))]
    return statistics.fmean(values) if values else None


def _pct(values, p: float) -> float | None:
    vals = sorted(v for v in values if v is not None and not (isinstance(v, float) and math.isnan(v)))
    return float(vals[int(p * (len(vals) - 1))]) if vals else None


def raw_measures(sents: list[dict]) -> dict:
    ranks = sorted(r for s in sents for r in s["ranks"])
    if len(ranks) < 50:
        raise ValueError("too little text to score (a scanned PDF without a text layer?)")
    words = sum(s["n"] for s in sents)
    is_ar = "clitics" in sents[0]
    pairs = [(a, b) for a, b in zip(sents, sents[1:]) if a["ch"] == b["ch"] and a["content"] and b["content"]]
    overlap = statistics.fmean(len(a["content"] & b["content"]) / len(a["content"] | b["content"])
                               for a, b in pairs) if pairs else None
    raw = {
        "words": words,
        # vocabulary size (most common words first) needed to know 95% / 98% of running words.
        # n95 drives reader coverage & vocab estimates; n98 estimates your vocabulary.
        "n95": ranks[int(0.95 * len(ranks))],
        "n98": ranks[int(0.98 * len(ranks))],
        "coverage": {n: bisect.bisect_right(ranks, n) / len(ranks) for n in COVERAGE_SIZES},
        "mtld": mtld([lem for s in sents for lem in s["lemmas"]]),
        "sentence_len": words / len(sents),
        "sent_len_p90": _pct((s["n"] for s in sents), 0.9),
        "depth": _mean(s["depth"] for s in sents),
        "overlap": overlap,
        "conn": 100 * sum(s["conn"] for s in sents) / words,
        "bits": _mean(s.get("bits") for s in sents),
    }
    if "zipf_cont" in sents[0]:
        n_kept = max(1, sum(s.get("n_kept", s["n"]) for s in sents))
        n_content = max(1, sum(s.get("n_content", 0) for s in sents))
        n_nouns = sum(s.get("n_nouns", 0) for s in sents)
        z_mean = _mean(z for s in sents for z in s["zipf_cont"])
        raw["zipf_cont"] = -z_mean if z_mean is not None else None
        raw["poly_3syl"] = sum(s.get("poly3", 0) for s in sents) / n_kept
        raw["prev_hard"] = sum(s.get("prev_hard", 0) for s in sents) / n_content
        raw["aoa"] = _mean(a for s in sents for a in s["aoa"])
        raw["aoa_p90"] = _pct((a for s in sents for a in s["aoa"]), 0.9)
        c_mean = _mean(c for s in sents for c in s["conc"])
        raw["abstract"] = -c_mean if c_mean is not None else None
        raw["noun_mods"] = sum(s.get("noun_mods", 0) for s in sents) / n_nouns if n_nouns else None
        raw["passive"] = _mean(float(s["passive"]) for s in sents if "passive" in s)
        raw["readabert"] = _mean(s.get("readabert") for s in sents)
        raw["readabert_p90"] = _pct((s.get("readabert") for s in sents), 0.9)
    if is_ar:
        n_content = max(1, sum(s.get("n_content", s["n"]) for s in sents))
        raw["clitics"] = sum(s["clitics"] for s in sents) / words
        raw["bplural"] = sum(s["bplural"] for s in sents) / max(1, sum(len(s["lemmas"]) for s in sents))
        raw["ambig"] = sum(s["ambig"] for s in sents) / n_content
        raw["voweled"] = sum(s["voweled"] for s in sents) / words
        raw["dialect"] = _mean(float(s["dialect"]) for s in sents if s["dialect"] is not None)
        ca_n = sum(s.get("ca_n", 0) for s in sents)
        raw["classical"] = sum(s.get("ca_sum", 0.0) for s in sents) / ca_n if ca_n else None
        raw["samer"] = _mean(level for s in sents for level in s["samer"])
        raw["samer_hard"] = sum(s.get("samer_hard", 0) for s in sents) / n_content
        raw["barec"] = _mean(s.get("barec") for s in sents)
        raw["barec_p90"] = _pct((s.get("barec") for s in sents), 0.9)
    return raw


def scale(value: float, measure: str, anchors: dict) -> float:
    lo, hi = anchors[measure]
    if measure in LOG_MEASURES:
        value = math.log10(max(value, 1))
    return max(0.0, min(100.0, 100 * (value - lo) / (hi - lo)))


def dimensions_from_anchors(raw: dict, lang: str, anchors: dict, mapping: dict | None = None) -> dict:
    dims = {}
    for dim, measures in (mapping or dimension_measures(lang)).items():
        parts = [scale(raw[m], m, anchors) for m in measures if raw.get(m) is not None and m in anchors]
        if parts:
            # Either spoken dialect or Classical Arabic raises register; averaging them would halve a pure text.
            dims[dim] = max(parts) if dim == "register" and len(parts) > 1 else statistics.fmean(parts)
    return dims


def dimensions(raw: dict, lang: str) -> dict:
    return dimensions_from_anchors(raw, lang, config(lang)["anchors"])


def combine(dims: dict, lang: str) -> float:
    weights = {"length": LENGTH_WEIGHT, **config(lang)["weights"]}  # fitted length weight (English v8) wins
    used = {k: w for k, w in weights.items() if k in dims and w > 0}
    return stretch(sum(dims[k] * w for k, w in used.items()) / sum(used.values()), config(lang))


def stretch(value: float, cfg: dict) -> float:
    """Spread the weighted average over the whole 0-100 range (English v8). An average of many components never
    reaches the ends, so a straight line maps two anchor scores to fixed points: the mean of the easiest book tier
    (picture books, first readers) to 5 and of the hardest tier to 95. Order and gaps keep their meaning."""
    st = cfg.get("stretch")
    if not st:
        return value
    (a, b), (lo, hi) = st["from"], st["to"]
    return max(0.0, min(100.0, lo + (value - a) * (hi - lo) / (b - a)))


def _sections(sents: list[dict], titles: list[str]):
    """(title, sentences) per chapter, or per fixed-size part when there are no chapters."""
    if len(titles) > 1:
        groups = {}
        for s in sents:
            groups.setdefault(s["ch"], []).append(s)
        pending, title = [], ""
        for ch in sorted(groups):
            if not pending:
                title = titles[ch]
            pending += groups[ch]
            if sum(s["n"] for s in pending) >= MIN_SECTION_WORDS:
                yield title, pending
                pending = []
        if pending:
            yield title, pending
        return
    part, words = [], 0
    for s in sents:
        part.append(s)
        words += s["n"]
        if words >= PART_WORDS:
            yield "", part
            part, words = [], 0
    if words >= PART_WORDS / 2:
        yield "", part


def score_book(sents: list[dict], lang: str, titles: list[str] | None = None) -> dict:
    raw = raw_measures(sents)
    sections = []
    for i, (title, part) in enumerate(_sections(sents, titles or [""])):
        try:
            part_raw = raw_measures(part)
        except ValueError:
            continue
        sections.append({"title": title.strip() or f"Part {i + 1}", "words": part_raw["words"],
                         "raw": _rounded(part_raw)})
    return rescore({"raw": _rounded(raw), "coverage": raw["coverage"], "sections": sections}, lang)


def _rounded(raw: dict) -> dict:
    return {k: (round(v, 3) if isinstance(v, float) else v) for k, v in raw.items() if k != "coverage"}


def rescore(book: dict, lang: str) -> dict:
    """Scores from saved raw measures: a recalibration only redoes this, not the language analysis."""
    dims = dimensions(book["raw"], lang)
    sections = []
    for s in book["sections"]:
        d = dimensions(s["raw"], lang)
        d.pop("length", None)  # a section's length says nothing about the book
        sections.append({**s, "score": round(combine(d, lang), 1)})
    return {
        "score": round(combine(dims, lang), 1),
        "dims": {k: round(v, 1) for k, v in dims.items()},
        "raw": book["raw"],
        "coverage": book["coverage"],
        "sections": sections,
    }
