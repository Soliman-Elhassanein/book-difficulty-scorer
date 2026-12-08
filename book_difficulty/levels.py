"""Estimated Lexile and ATOS levels for English books, from our own measures.

Lexile (MetaMetrics) and ATOS (Renaissance) are closed formulas, but their ingredients are published:
  Lexile  mean sentence length (log) and word frequency
  ATOS    sentence length, word length, word grade level, and book length
Each estimate here is a small linear model on our matching raw measures, fitted (with a robust loss, since some
published values belong to adapted editions) to the real Lexile/ATOS values collected for our books by
lexile_benchmark.py. They are estimates in each system's units, not official measures.

  uv run python -m book_difficulty.levels           fit, report cross-validated error, save levels.json
  uv run python -m book_difficulty.levels backfill  write lexile_est / atos_est for every book in the database
"""
import json
import math
import sys
from pathlib import Path

import numpy as np
from scipy.optimize import least_squares
from scipy.stats import spearmanr

ROOT = Path(__file__).resolve().parent.parent
MODEL = Path(__file__).resolve().parent / "levels.json"
NOT_PROSE = ("drama", "poetry", "plays", "verse")  # Lexile does not measure these (it labels them NP)


def _features(raw: dict, system: str) -> list[float] | None:
    """Each system's own ingredients, from our raw measures (None when one is missing)."""
    try:
        if system == "lexile":
            return [math.log(raw["sentence_len"]), raw["zipf_cont"]]
        return [raw["sentence_len"], raw["poly_3syl"], raw["aoa"], math.log10(max(raw["words"], 1))]
    except (KeyError, TypeError, ValueError):
        return None


FEATURE_NAMES = {"lexile": ["log sentence length", "content-word rarity"],
                 "atos": ["sentence length", "3+ syllable word share", "age of acquisition", "log10 words"]}


def _fit(X: np.ndarray, y: np.ndarray, scale: float) -> np.ndarray:
    A = np.column_stack([np.ones(len(X)), X])
    start = np.linalg.lstsq(A, y, rcond=None)[0]
    return least_squares(lambda c: A @ c - y, start, loss="huber", f_scale=scale).x


def fit() -> dict:
    from . import lexile_benchmark as lb
    rows = [r for r in lb.match(lb.records()) if not any(g in r["_genres"] for g in NOT_PROSE)]
    model, scale = {}, {"lexile": 150.0, "atos": 1.0}
    for system in ("lexile", "atos"):
        data = [(f, r[system]) for r in rows if r[system] is not None and (f := _features(r["_raw"], system))]
        X, y = np.array([d[0] for d in data], float), np.array([d[1] for d in data], float)
        folds = np.arange(len(y)) % 5
        pred = np.empty_like(y)
        for k in range(5):  # 5-fold cross-validation: every book is predicted by a model that never saw it
            c = _fit(X[folds != k], y[folds != k], scale[system])
            pred[folds == k] = np.column_stack([np.ones((folds == k).sum()), X[folds == k]]) @ c
        coef = _fit(X, y, scale[system])
        err = np.abs(pred - y)
        model[system] = {
            "intercept": float(coef[0]), "coef": dict(zip(FEATURE_NAMES[system], map(float, coef[1:]))),
            "n_books": int(len(y)), "cv_median_abs_error": float(np.median(err)),
            "cv_mean_abs_error": float(err.mean()), "cv_spearman": float(spearmanr(pred, y).statistic),
        }
        print(f"{system}: {len(y)} books; cross-validated median error {np.median(err):.2f}, "
              f"mean {err.mean():.2f}, rank match ρ {model[system]['cv_spearman']:.2f}")
    MODEL.write_text(json.dumps(model, indent=1) + "\n", encoding="utf-8")
    print(f"saved {MODEL}")
    return model


def estimate(raw: dict, lang: str = "en") -> dict:
    """{"lexile_est": int, "atos_est": float} for an English book, {} otherwise or before fitting."""
    if lang != "en" or not MODEL.exists():
        return {}
    model, out = json.loads(MODEL.read_text(encoding="utf-8")), {}
    for system, key, nd in (("lexile", "lexile_est", 0), ("atos", "atos_est", 1)):
        f = _features(raw, system)
        if f is not None and system in model:
            m = model[system]
            value = m["intercept"] + sum(c * x for c, x in zip(m["coef"].values(), f))
            out[key] = round(value) if nd == 0 else round(max(0.0, value), 1)
    return out


def backfill() -> None:
    """Add lexile_est / atos_est to every English book already in the database."""
    from contextlib import closing

    from . import cli, store
    with closing(store._connect(cli.LIBRARY)) as db, db:
        store._add_columns(db, "books", ["lexile_est", "atos_est"])
        cols = [c for c in store._columns(db, "books") if c.startswith("raw_")]
        n = 0
        for r in db.execute(f"SELECT id, lang, {', '.join(cols)} FROM books").fetchall():
            raw = {c[4:]: r[c] for c in cols if r[c] is not None}
            est = estimate(raw, r["lang"])
            db.execute("UPDATE books SET lexile_est = ?, atos_est = ? WHERE id = ?",
                       (est.get("lexile_est"), est.get("atos_est"), r["id"]))
            n += bool(est)
    print(f"estimated {n} books")


if __name__ == "__main__":
    backfill() if sys.argv[1:] == ["backfill"] else fit()
