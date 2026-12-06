"""Your ratings (and vocabulary test) -> your level per language -> how hard a new book will feel.

A rating is how hard a finished book felt, 0-100, where 50 means "just right, some effort".
"""
import math

import numpy as np

from . import score

JUST_RIGHT = 50
RECENCY = 0.8         # each older rating counts 0.8x the next newer one, so your level follows your growth
PERSONAL_MIN = 8      # ratings in a language before the tool learns which dimensions matter to you
RIDGE = 2000.0        # how strongly the personal weights stay near the calibrated ones
N95_PER_N98 = 0.4     # on books, the 95%-coverage vocabulary is ~0.35-0.45x the 98% one (7 Gutenberg books)
BANDS = [             # (upper bound of predicted feel minus 50, verdict)
    (-15, "too easy"),
    (-5, "easy"),
    (5, "comfortable"),
    (15, "slightly harder: a good stretch"),
    (math.inf, "too hard for now"),
]


def _rated(lang: str, ratings: dict, library: dict) -> list[tuple[dict, dict]]:
    """(book, rating) pairs in this language, newest rating first."""
    pairs = [(library[k], r) for k, r in ratings.items() if k in library and library[k]["lang"] == lang]
    return sorted(pairs, key=lambda p: p[1]["date"], reverse=True)


def level_from_vocab(size: float, lang: str) -> float:
    """Book score a reader who knows `size` words reads comfortably (98% coverage).

    shortcut: uses the vocabulary dimension alone and assumes the others sit at the same level;
    real ratings replace it quickly because it counts as one fading rating.
    """
    return score.scale(size * N95_PER_N98, "n95", score.config(lang)["anchors"])


def level(lang: str, ratings: dict, library: dict, tests: dict | None = None) -> float | None:
    """The book score that would feel just right (50) to you now."""
    entries = [(r["date"], b["score"] + JUST_RIGHT - r["rating"]) for b, r in _rated(lang, ratings, library)]
    test = (tests or {}).get(lang)
    if test:
        entries.append((test["date"], level_from_vocab(test["size"], lang)))
    if not entries:
        return None
    entries.sort(reverse=True)
    weights = [RECENCY**i for i in range(len(entries))]
    return sum(w * g for w, (_, g) in zip(weights, entries)) / sum(weights)


def _personal_weights(lang: str, pairs: list[tuple[dict, dict]]) -> tuple[float, dict] | None:
    """Ridge fit of your ratings on the book's dimensions, pulled toward the calibrated weights."""
    if len(pairs) < PERSONAL_MIN:
        return None
    base = {**score.config(lang)["weights"], "length": score.LENGTH_WEIGHT}
    names = [d for d, w in base.items() if w > 0 and all(d in b["dims"] for b, _ in pairs)]
    total = sum(base[d] for d in names)
    prior = np.array([base[d] / total for d in names])  # slope 1: equal to the book score
    X = np.array([[b["dims"][d] for d in names] for b, _ in pairs])
    y = np.array([r["rating"] for _, r in pairs], dtype=float)
    w = np.array([RECENCY**i for i in range(len(pairs))])
    # minimize sum w*(y - c - X.beta)^2 + RIDGE*|beta - prior|^2; the intercept c is not penalized
    xm, ym = (w @ X) / w.sum(), (w @ y) / w.sum()
    Xc, yc = X - xm, y - ym
    A = Xc.T @ (Xc * w[:, None]) + RIDGE * np.eye(len(names))
    beta = np.linalg.solve(A, Xc.T @ (yc * w) + RIDGE * prior)
    return float(ym - xm @ beta), dict(zip(names, beta.tolist()))


def predicted_feel(book: dict, ratings: dict, library: dict, tests: dict | None = None) -> tuple[float, str] | None:
    """(how hard this book should feel to you, 0-100; which model said so)."""
    found = _predicted_feel(book, ratings, library, tests)
    return None if found is None else (max(0.0, min(100.0, found[0])), found[1])


def _predicted_feel(book, ratings, library, tests):
    lang = book["lang"]
    pairs = _rated(lang, ratings, library)
    personal = _personal_weights(lang, pairs)
    if personal and all(d in book["dims"] for d in personal[1]):
        c, beta = personal
        return c + sum(beta[d] * book["dims"][d] for d in beta), f"personal model, {len(pairs)} ratings"
    lvl = level(lang, ratings, library, tests)
    if lvl is None:
        return None
    source = f"{len(pairs)} rating{'s' * (len(pairs) != 1)}" if pairs else "vocabulary test"
    return book["score"] - lvl + JUST_RIGHT, source


def verdict(feel: float) -> str:
    return next(name for bound, name in BANDS if feel - JUST_RIGHT < bound)


def _coverage_points(book: dict) -> list[tuple[int, float]]:
    return sorted((int(n), c) for n, c in book["coverage"].items())


def coverage_at(book: dict, known: float) -> float:
    """Share of the book's running words you likely know, given how many words you know."""
    points = _coverage_points(book)
    if known <= points[0][0]:
        return points[0][1]
    for (n0, c0), (n1, c1) in zip(points, points[1:]):
        if known <= n1:
            t = (math.log(known) - math.log(n0)) / (math.log(n1) - math.log(n0))
            return c0 + t * (c1 - c0)
    return points[-1][1]


def _known_for_coverage(book: dict, target: float) -> float:
    """Inverse of coverage_at: how many words give `target` coverage of this book."""
    points = _coverage_points(book)
    if target <= points[0][1]:
        return points[0][0]
    for (n0, c0), (n1, c1) in zip(points, points[1:]):
        if target <= c1:
            t = (target - c0) / (c1 - c0) if c1 > c0 else 1.0
            return math.exp(math.log(n0) + t * (math.log(n1) - math.log(n0)))
    return points[-1][0]


def vocab_size(lang: str, ratings: dict, library: dict, tests: dict | None = None) -> float | None:
    """Rough count of words you know.

    Each rated book gives one estimate: a book that felt just right (50) is read at about 98% coverage,
    one that felt 100 at about 95% (Hu & Nation 2000; Schmitt et al. 2011). A vocabulary test adds one.
    Newer estimates count more.
    """
    entries = []
    for b, r in _rated(lang, ratings, library):
        target = min(0.995, max(0.90, 0.98 - 0.0006 * (r["rating"] - JUST_RIGHT)))
        entries.append((r["date"], _known_for_coverage(b, target)))
    test = (tests or {}).get(lang)
    if test:
        entries.append((test["date"], test["size"]))
    if not entries:
        return None
    entries.sort(reverse=True)
    weights = [RECENCY**i for i in range(len(entries))]
    return math.exp(sum(w * math.log(v) for w, (_, v) in zip(weights, entries)) / sum(weights))
