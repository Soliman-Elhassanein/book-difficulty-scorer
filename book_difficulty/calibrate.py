"""Fit the scoring anchors and dimension weights on texts with known difficulty, and write weights.json.

  uv run python -m book_difficulty.calibrate            # both languages
  uv run python -m book_difficulty.calibrate --lang ar  # one language

English: CLEAR corpus, 4,724 passages with teacher-based ease scores (Crossley et al. 2023), CC BY-NC-SA.
Arabic:  BAREC corpus, 1,922 documents; target = mean of its sentences' 19-level labels
         (Elmadani, Habash & Taha-Thomure 2025), CC BY-SA.
Measures per passage are cached in data/calibration/, so a re-fit only re-runs the fitting.
"""
import argparse
import json
import math
import random
import statistics
import urllib.request
from pathlib import Path

import numpy as np
from scipy.optimize import nnls
from scipy.stats import pearsonr, spearmanr

from . import pipeline, score

ROOT = Path(__file__).resolve().parent.parent
CACHE = ROOT / "data" / "calibration"
CLEAR_URL = "https://raw.githubusercontent.com/scrosseye/CLEAR-Corpus/main/CLEAR_corpus_final.xlsx"
BAREC_URL = "https://huggingface.co/datasets/CAMeL-Lab/BAREC-Corpus-v1.0/resolve/main/data/{}-00000-of-00001.parquet"
# Direction of each measure, from the research (doc/research/difficulty-dimensions.md): +1 = harder as it
# rises. The data only decides weights. Corpus quirks can flip a raw correlation: in BAREC the voweled
# texts are the Quran and classical poetry, and children's songs surprise a news-trained language model,
# so tashkeel ambiguity and surprise look "easier" there. Every measure is still scored in its research
# direction, and every dimension keeps at least MIN_WEIGHT of the book score: the score has to reflect
# all of them, and a corpus quirk is a reason to fix the data, not to drop a dimension.
DIRECTION = {"mtld": 1, "sentence_len": 1, "depth": 1, "overlap": -1, "conn": -1, "bits": 1,
             "clitics": 1, "bplural": 1, "ambig": 1, "dialect": 1, "samer": 1}
MIN_WEIGHT = 0.05  # each dimension's smallest share of the book score (held-out cost: English r 0.606 -> 0.595)
LOW_PCT, HIGH_PCT = 2, 98  # a measure's 2nd percentile maps to 0 (or 100 if reversed), 98th to the other end;
# narrower (10/90) made most classic novels hit 100 on predictability, so books stopped being told apart
# Vocabulary size and length depend on how long the text is, so passage percentiles don't transfer to
# books. English anchors come from 7 Project Gutenberg books (Peter Rabbit 1k words to Kant 209k);
# Arabic ones from BAREC documents joined into book-length texts per source (see _arabic_books).
EN_BOOK_ANCHORS = {"n95": [math.log10(4000), math.log10(30000)], "words": [math.log10(2000), math.log10(250000)]}
FIT_DIMS = ["vocabulary", "variety", "syntax", "cohesion", "predictability", "morphology", "tashkeel", "register"]
RATE_MEASURES = ["mtld", "sentence_len", "depth", "overlap", "conn", "bits", "clitics", "bplural", "ambig", "dialect",
                 "samer"]


def _download(url: str, name: str) -> Path:
    CACHE.mkdir(parents=True, exist_ok=True)
    path = CACHE / name
    if not path.exists():
        print(f"downloading {name} ...")
        urllib.request.urlretrieve(url, path)
    return path


def _items(lang: str) -> list[dict]:
    """[{id, text, target (higher = harder), split}]"""
    import pandas as pd
    if lang == "en":
        df = pd.read_excel(_download(CLEAR_URL, "clear.xlsx"))
        rng = random.Random(7)
        return [{"id": str(r.ID), "text": r.Excerpt, "target": -float(r.BT_easiness),
                 "split": "test" if rng.random() < 0.2 else "train"} for r in df.itertuples()]
    frames = [pd.read_parquet(_download(BAREC_URL.format(s), f"barec-{s}.parquet")).assign(split=s)
              for s in ("train", "dev", "test")]
    df = pd.concat(frames)
    df["level"] = df.Readability_Level_19.astype(int)
    items = []
    for doc, g in df.groupby("Document", sort=False):
        items.append({"id": doc, "text": "\n".join(g.Sentence), "target": float(g.level.mean()),
                      "split": "test" if g.split.iloc[0] == "test" else "train", "source": g.Source.iloc[0]})
    return items


def _measure_one(job: tuple[str, str, str]) -> tuple[str, dict | None]:
    key, text, lang = job
    import torch
    torch.set_num_threads(2)
    try:
        raw = score.raw_measures(pipeline.sentences([("", text)], lang))
        return key, {k: v for k, v in raw.items() if k != "coverage"}
    except ValueError:
        return key, None  # too short to score


def _measure_all(lang: str, items: list[dict], workers: int = 1) -> dict:
    """Raw measures per item, cached on disk."""
    import multiprocessing as mp
    path = CACHE / f"measures-{lang}-v{score.VERSION[lang]}.json"
    CACHE.mkdir(parents=True, exist_ok=True)
    done = json.loads(path.read_text()) if path.exists() else {}
    jobs = [(it["id"], it["text"], lang) for it in items if it["id"] not in done]
    pool = mp.get_context("spawn").Pool(workers) if workers > 1 else None
    results = pool.imap_unordered(_measure_one, jobs, chunksize=4) if pool else map(_measure_one, jobs)
    for i, (key, raw) in enumerate(results, 1):
        done[key] = raw
        if i % 100 == 0 or i == len(jobs):
            print(f"  {lang}: measured {len(done)}/{len(items)}")
            path.write_text(json.dumps(done))
    if pool:
        pool.close()
    return done


def _arabic_books(items: list[dict], split: str | None) -> list[dict]:
    """BAREC documents joined per source into book-length texts, with the source's mean level."""
    by_src = {}
    for it in items:
        if split is None or it["split"] == split:
            by_src.setdefault(it["source"], []).append(it)
    books = []
    for src, docs in by_src.items():
        text = "\n".join(d["text"] for d in docs)
        if len(text.split()) >= 3000:
            books.append({"name": src, "text": text, "target": statistics.fmean(d["target"] for d in docs),
                          "words": len(text.split())})
    return books


def _anchors(lang: str, rows: list[tuple[dict, float]]) -> dict:
    anchors = {}
    for m in RATE_MEASURES:
        vals = [(r[m], t) for r, t in rows if r.get(m) is not None]
        if len(vals) < 50 or len({v for v, _ in vals}) < 5:
            continue
        xs = [v for v, _ in vals]
        rho = spearmanr(xs, [t for _, t in vals]).statistic
        anchors.setdefault("_direction", {})[m] = round(float(rho), 3)
        lo, hi = np.percentile(xs, [LOW_PCT, HIGH_PCT])
        if hi == lo:  # a constant can't be scored
            continue
        # orient so 100 = harder, following the research direction rather than this corpus
        anchors[m] = [float(lo), float(hi)] if DIRECTION[m] > 0 else [float(hi), float(lo)]
        if rho * DIRECTION[m] < 0:
            anchors.setdefault("_conflicts", []).append(m)
    return anchors


def _fit(lang: str, rows: list[tuple[dict, float]], anchors: dict) -> dict:
    """Weights for the dimensions that best predict the target (standardized), each at least MIN_WEIGHT."""
    dims_rows = []
    for raw, t in rows:
        dims = {}
        for dim, measures in score.dimension_measures(lang).items():
            parts = [score.scale(raw[m], m, anchors) for m in measures if raw.get(m) is not None and m in anchors]
            if parts:
                dims[dim] = statistics.fmean(parts)
        dims_rows.append((dims, t))
    names = [d for d in FIT_DIMS if sum(d in dr for dr, _ in dims_rows) > 0.9 * len(dims_rows)]
    X = np.array([[dr.get(d, 50.0) for d in names] for dr, _ in dims_rows])
    y = np.array([t for _, t in dims_rows])
    Xc, yc = X - X.mean(0), (y - y.mean()) / y.std()
    return {n: round(float(v), 4) for n, v in zip(names, _floored_weights(Xc, yc))}


def _floored_weights(X: np.ndarray, y: np.ndarray) -> np.ndarray:
    """Least squares on X, with every weight at least MIN_WEIGHT of their sum; returns weights summing to 1.

    Write each weight as u = z + a*sum(z) with z >= 0 and a = MIN_WEIGHT / (1 - k*MIN_WEIGHT): then every
    u is at least MIN_WEIGHT of sum(u), and fitting z is a plain non-negative least squares on X(I + a).
    """
    k = X.shape[1]
    a = MIN_WEIGHT / (1 - k * MIN_WEIGHT)
    lift = np.eye(k) + a * np.ones((k, k))
    z, _ = nnls(X @ lift, y)
    u = lift @ (z if z.sum() > 0 else np.ones(k))
    return u / u.sum()


def _evaluate(lang: str, rows: list[tuple[dict, float]], cfg: dict) -> dict:
    preds, ys, per_dim = [], [], {}
    for raw, t in rows:
        dims = {}
        for dim, measures in score.dimension_measures(lang).items():
            parts = [score.scale(raw[m], m, cfg["anchors"]) for m in measures if raw.get(m) is not None and m in cfg["anchors"]]
            if parts:
                dims[dim] = statistics.fmean(parts)
                per_dim.setdefault(dim, []).append((dims[dim], t))
        used = {k: v for k, v in cfg["weights"].items() if k in dims and v > 0}
        preds.append(sum(dims[k] * v for k, v in used.items()) / sum(used.values()))
        ys.append(t)
    return {
        "n": len(ys),
        "pearson_r": round(float(pearsonr(preds, ys).statistic), 3),
        "spearman_rho": round(float(spearmanr(preds, ys).statistic), 3),
        "per_dimension_rho": {d: round(float(spearmanr([a for a, _ in v], [b for _, b in v]).statistic), 3)
                              for d, v in per_dim.items() if len(v) > 10 and d != "length"},
    }


def calibrate(lang: str, limit: int | None = None, workers: int = 1) -> dict:
    items = _items(lang)
    if limit:  # quick smoke test on a random subset
        items = random.Random(1).sample(items, limit)
    print(f"{lang}: {len(items)} texts")
    measures = _measure_all(lang, items, workers)
    rows = {s: [(measures[it["id"]], it["target"]) for it in items if it["split"] == s and measures.get(it["id"])]
            for s in ("train", "test")}
    anchors = _anchors(lang, rows["train"])
    direction = anchors.pop("_direction", {})
    conflicts = anchors.pop("_conflicts", [])
    if lang == "en":
        anchors.update(EN_BOOK_ANCHORS)
    else:
        books = _arabic_books(items, None)
        print(f"  ar: measuring {len(books)} book-length texts for vocabulary/length anchors")
        book_raw = [score.raw_measures(pipeline.sentences([("", b["text"])], lang)) for b in books]
        logs = [math.log10(r["n95"]) for r in book_raw]
        anchors["n95"] = [float(np.percentile(logs, LOW_PCT)), float(np.percentile(logs, HIGH_PCT))]
        anchors["words"] = EN_BOOK_ANCHORS["words"]
    weights = _fit(lang, rows["train"], anchors)
    cfg = {"anchors": anchors, "weights": weights}
    fit = {"train": _evaluate(lang, rows["train"], cfg), "test": _evaluate(lang, rows["test"], cfg),
           "direction_rho": direction, "against_research_direction": conflicts}
    if lang == "ar":
        _write(lang, {**cfg, "fit": fit})  # the book check below scores through weights.json
        score.config.cache_clear()
        test_books = _arabic_books(items, "test")
        scored = [(score.score_book(pipeline.sentences([("", b["text"])], lang), lang)["score"], b) for b in test_books]
        fit["test_books"] = {
            "spearman_rho": round(float(spearmanr([s for s, _ in scored], [b["target"] for _, b in scored]).statistic), 3),
            "books": sorted(([b["name"], round(b["target"], 2), s, b["words"]] for s, b in scored), key=lambda x: x[1]),
        }
    cfg["fit"] = fit
    return cfg


def _write(lang: str, cfg: dict) -> None:
    data = json.loads(score.WEIGHTS_FILE.read_text()) if score.WEIGHTS_FILE.exists() else {}
    data[lang] = cfg
    score.WEIGHTS_FILE.write_text(json.dumps(data, ensure_ascii=False, indent=1))


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--lang", choices=["en", "ar"], action="append")
    p.add_argument("--limit", type=int, help="use only N random texts (smoke test; don't keep its weights)")
    p.add_argument("--workers", type=int, default=1, help="measure texts in this many processes")
    args = p.parse_args()
    for lang in args.lang or ["en", "ar"]:
        cfg = calibrate(lang, args.limit, args.workers)
        _write(lang, cfg)
        score.config.cache_clear()
        print(json.dumps({lang: {"weights": cfg["weights"], "fit": {k: v for k, v in cfg["fit"].items()}}},
                         ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
