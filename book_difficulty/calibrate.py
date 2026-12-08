"""Fit the scoring anchors and dimension weights on texts with known difficulty, and write weights.json.

  uv run python -m book_difficulty.calibrate            # both languages
  uv run python -m book_difficulty.calibrate --lang ar  # one language

English: CLEAR corpus, 4,724 passages with teacher-based ease scores (Crossley et al. 2023), CC BY-NC-SA.
Arabic:  BAREC corpus, 1,922 documents; target = mean of its sentences' 19-level labels
         (Elmadani, Habash & Taha-Thomure 2025), CC BY-SA.
Measures per passage are cached in results/calibration/, so a re-fit only re-runs the fitting.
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
CACHE = ROOT / "data" / "calibration"        # downloaded CLEAR and BAREC
MEASURES = ROOT / "results" / "calibration"  # their measures, computed once per scorer version
CLEAR_URL = "https://raw.githubusercontent.com/scrosseye/CLEAR-Corpus/main/CLEAR_corpus_final.xlsx"
BAREC_URL = "https://huggingface.co/datasets/CAMeL-Lab/BAREC-Corpus-v1.0/resolve/main/data/{}-00000-of-00001.parquet"
# Direction of each measure, from the research (doc/research/difficulty-dimensions.md): +1 = harder as it
# rises. The data only decides weights. Corpus quirks can flip a raw correlation: in BAREC the voweled
# texts are the Quran and classical poetry, and children's songs surprise a news-trained language model,
# so tashkeel ambiguity and surprise look "easier" there. Every measure is still scored in its research
# direction, and every dimension keeps at least MIN_WEIGHT of the book score: the score has to reflect
# all of them, and a corpus quirk is a reason to fix the data, not to drop a dimension.
DIRECTION = {"mtld": 1, "sentence_len": 1, "sent_len_p90": 1, "depth": 1, "overlap": -1, "conn": -1, "bits": 1,
             "zipf_cont": 1, "poly_3syl": 1, "prev_hard": 1, "aoa": 1, "aoa_p90": 1, "abstract": 1,
             "noun_mods": 1, "passive": 1, "readabert": 1, "readabert_p90": 1,
             "clitics": 1, "bplural": 1, "ambig": 1, "dialect": 1, "classical": 1, "samer": 1, "samer_hard": 1,
             "barec": 1, "barec_p90": 1}
MIN_WEIGHT = 0.05  # each dimension's smallest share of the book score (held-out cost: English r 0.606 -> 0.595)
MIN_COMPONENT_WEIGHT = 0.02  # English: each of the 17 measures' smallest share (17 x 0.02 = 34% held by floors)
MAX_NEURAL_WEIGHT = 0.30  # cap neural readability so the interpretable dimensions keep >= 70%
LOW_PCT, HIGH_PCT = 2, 98  # a measure's 2nd percentile maps to 0 (or 100 if reversed), 98th to the other end;
# English uses 1st/99th so classic books don't saturate predictably at 100 while fitting remains balanced
EN_LOW_PCT, EN_HIGH_PCT = 1, 99
# narrower (10/90) made most classic novels hit 100 on predictability, so books stopped being told apart
# Vocabulary size and length depend on how long the text is, so passage percentiles don't transfer to
# books. English anchors come from 7 Project Gutenberg books (Peter Rabbit 1k words to Kant 209k);
# Arabic ones from BAREC documents joined into book-length texts per source (see _arabic_books).
EN_BOOK_ANCHORS = {"n95": [math.log10(4000), math.log10(30000)], "words": [math.log10(2000), math.log10(250000)]}
FIT_DIMS = ["vocabulary", "word_load", "variety", "syntax", "cohesion", "predictability",
            "morphology", "tashkeel", "register"]
RATE_MEASURES = ["mtld", "sentence_len", "sent_len_p90", "depth", "overlap", "conn", "bits",
                 "zipf_cont", "poly_3syl", "prev_hard", "aoa", "aoa_p90", "abstract",
                 "noun_mods", "passive", "readabert", "readabert_p90",
                 "clitics", "bplural", "ambig", "dialect", "classical", "samer", "samer_hard",
                 "barec", "barec_p90"]
# Non-prose or artifact-heavy BAREC sources excluded from prose calibration (multiple-choice ArabicMMLU,
# voweled scripture, poetry, children's songs, voweled WikiNews).
BAREC_EXCLUDE = {
    "ArabicMMLU", "Quran", "Hadith", "Spacetoon Songs", "WikiNews",
    "New Testament", "Old Testament", "Hanging Odes", "My Language Sings", "Poems and News",
    "Poems of Suleiman Al-Issa",
}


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
                 "categ": str(r.Categ), "split": "test" if rng.random() < 0.2 else "train"} for r in df.itertuples()]
    frames = [pd.read_parquet(_download(BAREC_URL.format(s), f"barec-{s}.parquet")).assign(split=s)
              for s in ("train", "dev", "test")]
    df = pd.concat(frames)
    df["level"] = df.Readability_Level_19.astype(int)
    items = []
    for doc, g in df.groupby("Document", sort=False):
        orig_split = g.split.iloc[0]
        items.append({"id": doc, "text": "\n".join(g.Sentence), "target": float(g.level.mean()),
                      "split": "test" if orig_split == "test" else "train", "orig_split": orig_split,
                      "source": g.Source.iloc[0]})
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

    import torch
    if workers > 2 and torch.cuda.is_available():
        print(f"  {lang}: capping GPU workers to 2 to avoid CUDA memory contention")
        workers = 2
    path = MEASURES / f"measures-{lang}-v{score.VERSION[lang]}.json"
    MEASURES.mkdir(parents=True, exist_ok=True)
    done = json.loads(path.read_text()) if path.exists() else {}
    jobs = [(it["id"], it["text"], lang) for it in items if it["id"] not in done]
    pool = mp.get_context("spawn").Pool(workers) if workers > 1 else None
    try:
        results = pool.imap_unordered(_measure_one, jobs, chunksize=4) if pool else map(_measure_one, jobs)
        for i, (key, raw) in enumerate(results, 1):
            done[key] = raw
            if i % 100 == 0 or i == len(jobs):
                print(f"  {lang}: measured {len(done)}/{len(items)}")
                path.write_text(json.dumps(done))
    finally:
        if pool:
            pool.close()
            pool.join()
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


def _anchors(lang: str, rows: list[tuple[dict, float]],
             low_pct: float = LOW_PCT, high_pct: float = HIGH_PCT) -> dict:
    anchors = {}
    for m in RATE_MEASURES:
        vals = [(r[m], t) for r, t in rows if r.get(m) is not None]
        if len(vals) < 50 or len({v for v, _ in vals}) < 5:
            continue
        xs = [v for v, _ in vals]
        rho = spearmanr(xs, [t for _, t in vals]).statistic
        anchors.setdefault("_direction", {})[m] = round(float(rho), 3)
        lo, hi = np.percentile(xs, [low_pct, high_pct])
        if hi == lo:  # a constant can't be scored
            continue
        # orient so 100 = harder, following the research direction rather than this corpus
        anchors[m] = [float(lo), float(hi)] if DIRECTION[m] > 0 else [float(hi), float(lo)]
        if rho * DIRECTION[m] < 0:
            anchors.setdefault("_conflicts", []).append(m)
    return anchors


def _fit(lang: str, rows: list[tuple[dict, float]], anchors: dict, sample_weights: list[float] | None = None,
         min_weight: float = MIN_WEIGHT, fit_names: list[str] = FIT_DIMS) -> dict:
    """Weights for the dimensions that best predict the target (standardized), each at least min_weight."""
    dims_rows = [(score.dimensions_from_anchors(raw, lang, anchors), t) for raw, t in rows]
    names = [d for d in fit_names if sum(d in dr for dr, _ in dims_rows) > 0.9 * len(dims_rows)]
    X = np.array([[dr.get(d, 50.0) for d in names] for dr, _ in dims_rows])
    y = np.array([t for _, t in dims_rows])
    sw = np.sqrt(np.array(sample_weights, dtype=float)) if sample_weights is not None else np.ones(len(y))
    w_norm = (sw**2) / (sw**2).sum()
    xm, ym = w_norm @ X, float(w_norm @ y)
    ystd = float(np.sqrt(w_norm @ ((y - ym) ** 2))) or 1.0
    Xc, yc = (X - xm) * sw[:, None], ((y - ym) / ystd) * sw
    return {n: round(float(v), 4) for n, v in zip(names, _floored_weights(Xc, yc, min_weight))}


def _floored_weights(X: np.ndarray, y: np.ndarray, min_weight: float = MIN_WEIGHT) -> np.ndarray:
    """Least squares on X, with every weight at least min_weight of their sum; returns weights summing to 1.

    Write each weight as u = z + a*sum(z) with z >= 0 and a = min_weight / (1 - k*min_weight): then every
    u is at least min_weight of sum(u), and fitting z is a plain non-negative least squares on X(I + a).
    """
    k = X.shape[1]
    a = min_weight / (1 - k * min_weight)
    lift = np.eye(k) + a * np.ones((k, k))
    z, _ = nnls(X @ lift, y)
    u = lift @ (z if z.sum() > 0 else np.ones(k))
    return u / u.sum()


def _evaluate(lang: str, rows: list[tuple[dict, float]], cfg: dict, neural: bool = True) -> dict:
    preds, ys, per_dim = [], [], {}
    for raw, t in rows:
        dims = score.dimensions_from_anchors(raw, lang, cfg["anchors"])
        if not neural:
            for k in score.NEURAL:
                dims.pop(k, None)
        for d, val in dims.items():
            per_dim.setdefault(d, []).append((val, t))
        used = {k: v for k, v in cfg["weights"].items() if k in dims and v > 0}
        preds.append(sum(dims[k] * v for k, v in used.items()) / sum(used.values()))
        ys.append(t)
    if len(ys) < 2 or len(set(preds)) < 2 or len(set(ys)) < 2:
        return {"n": len(ys), "pearson_r": None, "spearman_rho": None, "per_dimension_rho": {}}
    return {
        "n": len(ys),
        "pearson_r": round(float(pearsonr(preds, ys).statistic), 3),
        "spearman_rho": round(float(spearmanr(preds, ys).statistic), 3),
        "per_dimension_rho": {d: round(float(spearmanr([a for a, _ in v], [b for _, b in v]).statistic), 3)
                              for d, v in per_dim.items() if len(v) > 10 and d != "length"},
    }


def _source_weights(its: list[dict]) -> list[float]:
    counts: dict[str, int] = {}
    for it in its:
        counts[it["source"]] = counts.get(it["source"], 0) + 1
    return [1.0 / math.sqrt(counts[it["source"]]) for it in its]


def _cap_neural(weights: dict) -> dict:
    """Scale the neural measures down to MAX_NEURAL_WEIGHT together if they exceed it, the rest up to match."""
    neural = sum(w for k, w in weights.items() if k in score.NEURAL)
    if neural <= MAX_NEURAL_WEIGHT:
        return weights
    rest = 1.0 - neural
    return {k: round(w * (MAX_NEURAL_WEIGHT / neural if k in score.NEURAL else (1 - MAX_NEURAL_WEIGHT) / rest), 4)
            for k, w in weights.items()}


def _neural_blend(lang: str, dev_rows: list[tuple[dict, float]], anchors: dict, interp_w: dict) -> float:
    """Fit readability share on BAREC dev (not train, to avoid memorization), clamped to [MIN_WEIGHT, MAX_NEURAL_WEIGHT]."""
    pairs = []
    for raw, t in dev_rows:
        dims = score.dimensions_from_anchors(raw, lang, anchors)
        if "readability" not in dims:
            continue
        used = {k: v for k, v in interp_w.items() if k in dims and v > 0}
        if not used:
            continue
        comp = sum(dims[k] * v for k, v in used.items()) / sum(used.values())
        pairs.append((comp, dims["readability"], t))
    if len(pairs) < 20:
        return MIN_WEIGHT
    X = np.array([[c, n] for c, n, _ in pairs])
    y = np.array([t for _, _, t in pairs])
    Xc, yc = X - X.mean(0), (y - y.mean()) / (y.std() or 1.0)
    z, _ = nnls(Xc, yc)
    if z.sum() <= 0:
        return MIN_WEIGHT
    return round(float(max(MIN_WEIGHT, min(MAX_NEURAL_WEIGHT, z[1] / z.sum()))), 4)


def _genre_bias(items: list[dict], measures: dict, cfg: dict) -> float | None:
    """Mean standardized residual (pred_z - target_z) on Info minus Lit (0 = unbiased)."""
    scored = []
    for it in items:
        raw = measures.get(it["id"])
        if not raw or not it.get("categ"):
            continue
        dims = score.dimensions_from_anchors(raw, "en", cfg["anchors"])
        used = {k: v for k, v in cfg["weights"].items() if k in dims and v > 0}
        if used:
            scored.append((sum(dims[k] * v for k, v in used.items()) / sum(used.values()), it["target"], it["categ"]))
    if len(scored) < 20:
        return None
    preds = np.array([p for p, _, _ in scored])
    ys = np.array([y for _, y, _ in scored])
    res = (preds - preds.mean()) / (preds.std() or 1.0) - (ys - ys.mean()) / (ys.std() or 1.0)
    info_r = [float(r) for r, (_, _, c) in zip(res, scored) if c == "Info"]
    lit_r = [float(r) for r, (_, _, c) in zip(res, scored) if c == "Lit"]
    return round(statistics.fmean(info_r) - statistics.fmean(lit_r), 3) if info_r and lit_r else None


def calibrate(lang: str, limit: int | None = None, workers: int = 1) -> dict:
    items = _items(lang)
    if limit:  # quick smoke test on a random subset
        items = random.Random(1).sample(items, limit)
    print(f"{lang}: {len(items)} texts")
    measures = _measure_all(lang, items, workers)
    if lang == "en":
        by_split = {s: [it for it in items if it["split"] == s and measures.get(it["id"])] for s in ("train", "test")}
        rows = {s: [(measures[it["id"]], it["target"]) for it in its] for s, its in by_split.items()}
        anchors = _anchors(lang, rows["train"], EN_LOW_PCT, EN_HIGH_PCT)
        direction = anchors.pop("_direction", {})
        conflicts = anchors.pop("_conflicts", [])
        anchors.update(EN_BOOK_ANCHORS)
        # one weight per measure, fitted together on CLEAR train; the neural measures share at most MAX_NEURAL_WEIGHT
        weights = _cap_neural(_fit(lang, rows["train"], anchors, min_weight=MIN_COMPONENT_WEIGHT,
                                   fit_names=score.EN_COMPONENTS))
        cfg = {"anchors": anchors, "weights": weights}
        info_rows = [(measures[it["id"]], it["target"]) for it in by_split["test"] if it.get("categ") == "Info"]
        lit_rows = [(measures[it["id"]], it["target"]) for it in by_split["test"] if it.get("categ") == "Lit"]
        fit = {
            "train": _evaluate(lang, rows["train"], cfg),
            "test": _evaluate(lang, rows["test"], cfg),
            "test_no_neural": _evaluate(lang, rows["test"], cfg, neural=False),
            "test_info": _evaluate(lang, info_rows, cfg),
            "test_lit": _evaluate(lang, lit_rows, cfg),
            "info_lit_bias_sd": _genre_bias(by_split["test"], measures, cfg),
            "direction_rho": direction,
            "against_research_direction": conflicts,
        }
        cfg["fit"] = fit
        return cfg

    all_non_test = [it for it in items if it["split"] != "test" and measures.get(it["id"])]
    clean_train = [it for it in all_non_test if it["source"] not in BAREC_EXCLUDE] or all_non_test
    clean_dev = [it for it in clean_train if it.get("orig_split") == "dev"] or [
        it for it in all_non_test if it.get("orig_split") == "dev"]
    clean_test = [it for it in items if it["split"] == "test" and measures.get(it["id"])
                  and it["source"] not in BAREC_EXCLUDE]
    all_test = [it for it in items if it["split"] == "test" and measures.get(it["id"])]

    train_rows = [(measures[it["id"]], it["target"]) for it in clean_train]
    all_train_rows = [(measures[it["id"]], it["target"]) for it in all_non_test]
    dev_rows = [(measures[it["id"]], it["target"]) for it in clean_dev]
    test_rows = [(measures[it["id"]], it["target"]) for it in (clean_test or all_test)]

    anchors = _anchors(lang, train_rows)
    direction = anchors.pop("_direction", {})
    conflicts = anchors.pop("_conflicts", [])
    # Anchor Classical Arabic across all non-test BAREC (needs Quran/Hadith/Odes alongside MSA),
    # dialect across non-MMLU texts if clean prose has near-zero dialect, and BAREC neural on dev only.
    all_anchors = _anchors(lang, all_train_rows)
    if "classical" in all_anchors:
        anchors["classical"] = all_anchors["classical"]
        if "classical" in all_anchors.get("_direction", {}):
            direction["classical"] = all_anchors["_direction"]["classical"]
    if anchors.get("dialect", [0.0, 0.0])[1] < 0.1:
        no_mmlu_rows = [(measures[it["id"]], it["target"]) for it in all_non_test if it["source"] != "ArabicMMLU"]
        no_mmlu_anc = _anchors(lang, no_mmlu_rows)
        anchors["dialect"] = no_mmlu_anc["dialect"] if no_mmlu_anc.get("dialect", [0.0, 0.0])[1] >= 0.1 else [0.0, 0.5]
    if len(dev_rows) >= 50:
        dev_anc = _anchors(lang, dev_rows)
        for m in ("barec", "barec_p90"):
            if m in dev_anc:
                anchors[m] = dev_anc[m]

    books = _arabic_books(items, None)
    if books:
        print(f"  ar: measuring {len(books)} book-length texts for vocabulary/length anchors")
        book_raw = [score.raw_measures(pipeline.sentences([("", b["text"])], lang)) for b in books]
        logs = [math.log10(r["n95"]) for r in book_raw]
        anchors["n95"] = [float(np.percentile(logs, LOW_PCT)), float(np.percentile(logs, HIGH_PCT))]
    anchors["words"] = EN_BOOK_ANCHORS["words"]

    sw = _source_weights(clean_train)
    interp_w = _fit(lang, train_rows, anchors, sw)
    w_neural = _neural_blend(lang, dev_rows, anchors, interp_w)
    scaled_w = _fit(lang, train_rows, anchors, sw, min_weight=MIN_WEIGHT / (1.0 - w_neural))
    weights = {k: round(float(v * (1.0 - w_neural)), 4) for k, v in scaled_w.items()}
    weights["readability"] = round(float(1.0 - sum(weights.values())), 4)

    cfg = {"anchors": anchors, "weights": weights}
    fit = {"train": _evaluate(lang, train_rows, cfg), "test": _evaluate(lang, test_rows, cfg),
           "test_all": _evaluate(lang, [(measures[it["id"]], it["target"]) for it in all_test], cfg),
           "direction_rho": direction, "against_research_direction": conflicts}
    test_books = _arabic_books(items, "test") if not limit else []
    if len(test_books) >= 2:
        _write(lang, {**cfg, "fit": fit})  # the book check below scores through weights.json
        score.config.cache_clear()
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


def rescore_library(lang: str) -> int:
    """Redo every saved book's scores of this language from its stored raw measures, under the new weights."""
    from contextlib import closing

    from . import cli, store
    if not cli.LIBRARY.exists():
        return 0
    with closing(store._connect(cli.LIBRARY)) as db:
        sources = [r[0] for r in db.execute("SELECT DISTINCT source FROM books")]
    cal, n = cli._calibration_id(lang), 0
    for src in sources:
        books = [{**b, **score.rescore(b, lang), "calibration": cal} for b in store.load(cli.LIBRARY, src).values()
                 if b.get("lang") == lang and b.get("raw") and all("raw" in s for s in b["sections"])]
        store.save_all(cli.LIBRARY, books, src)
        n += len(books)
    return n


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
        if not args.limit:
            print(f"{lang}: rescored {rescore_library(lang)} saved books under the new weights")
        print(json.dumps({lang: {"weights": cfg["weights"], "fit": {k: v for k, v in cfg["fit"].items()}}},
                         ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
