"""English weights fitted on every labelled dataset at once, each dataset with its own learned conversion line.

  uv run python -m book_difficulty.joint            # fit, report, write weights.json (en), rescore the library
  uv run python -m book_difficulty.joint --dry-run  # fit and report only

Each dataset keeps its own labels (CEFR 1-6, OneStop 1-3, tiers 1-4, McGuffey 0-6, Amazon grade, CLEAR difficulty).
The book score is s = sum(w_k * component_k) with one weight per measure plus length, each >= MIN_WEIGHT, summing
to 1. Each labelled dataset d gets a line  label ~ a_d + b_d * s;  pair datasets (same content, two versions;
translation ladders) only say which text is harder:  1 ~ b_p * (s_harder - s_easier).  Lines and weights are fitted
in turns until both settle. Errors are measured in each dataset's own units over its label spread, so a dataset
whose labels barely follow the text gets a flat line and little pull on the weights. Lexile and ATOS are never used.

Length keeps at most LENGTH_CAP of the score, and the weighted average is stretched so the easiest 1% of all
texts we have lands at 2 and the hardest 1% at 98.

Every dataset is split 60/20/20 into train / validation / test, stratified by label; texts that belong together
(the three OneStop versions of an article, every text of a work in the pairs and ladders, a book that is in two
sets) always land in the same split. CLEAR keeps its own 20% test split. Validation picks how much each dataset
counts; test is read once, for the report. Rows go to results/joint/rows.csv (one per text: label, the label
mapped onto the 0-100 score through its dataset's line, and the score), for plotting.
"""
import argparse
import csv
import json
import random
import statistics
from pathlib import Path

import numpy as np
from scipy.optimize import lsq_linear
from scipy.stats import spearmanr

from . import benchmark_en as be
from . import calibrate, score

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "results" / "joint"
MIN_WEIGHT = 0.02  # every measure (and length) keeps at least this share: the score reflects all of them
LENGTH_CAP = 0.15  # most book-level labels reward length (picture books are short); left free it took 32%
NAMES = score.EN_COMPONENTS + ["length"]
SCALE_SETS = ["clear", "onestop", "cambridge", "elg", "tiers", "mcguffey", "amazon"]
PAIR_SETS = ["versions", "ladders"]
LABELS = {"clear": "CLEAR difficulty (teachers)", "onestop": "OneStopEnglish level 1-3",
          "cambridge": "Cambridge exam CEFR 1-6", "elg": "ELG CEFR 1-6", "tiers": "book tier 1-4",
          "mcguffey": "McGuffey reader 0-6", "amazon": "Amazon grade (lower end)",
          "versions": "same content, two versions", "ladders": "translation ladders"}
CEFR_NAMES = {1.0: "A1", 1.5: "A1+", 2.0: "A2", 2.5: "A2+", 3.0: "B1", 3.5: "B1+", 4.0: "B2", 4.5: "B2+",
              5.0: "C1", 6.0: "C2"}
SPLIT_PATTERN = ["train", "val", "train", "test", "train"]  # 60 / 20 / 20, every split reached by 5 units


# ---------- data ----------

def _items(workers: int) -> tuple[dict, list[dict]]:
    """{dataset: [item]} with id, label, group, raw measures; and the pair rows."""
    be.ELG_MAX = 10**6  # all of ELG, not the benchmark's balanced 300
    sets = {"onestop": be._onestop(), "cambridge": be._cambridge(), "elg": be._elg(), "tiers": be._books(),
            "mcguffey": be._mcguffey(), "versions": be._versions(), "ladders": be._ladders()}
    raw = be.measure([it for its in sets.values() for it in its], workers)
    clear_raw = json.loads((calibrate.MEASURES / f"measures-en-v{score.VERSION['en']}.json").read_text())
    out = {"clear": [{"id": f"clear:{it['id']}", "label": it["target"], "raw": clear_raw.get(it["id"]),
                      "clear_split": it["split"], "title": it["id"]} for it in calibrate._items("en")]}
    for name in ("onestop", "cambridge", "elg", "tiers", "mcguffey"):
        out[name] = [{**it, "raw": raw.get(it["id"])} for it in sets[name]]
    from . import lexile_benchmark as lb
    out["amazon"] = [{"id": f"amazon:{r['source']}:{r['book']}", "label": float(r["grade"]), "raw": r["_raw"],
                      "title": r["book"]} for r in lb.match(lb.records()) if r["grade"] is not None]
    pairs = []
    for hard, easy, _conf, what in be.VERSION_PAIRS:
        pairs.append({"set": "versions", "hard": f"book:{hard}", "easy": f"book:{easy}", "group": what.split(":")[0]
                      .split(" vs ")[0].split(" (")[0], "title": what})
    for work, keys in be.LADDERS.items():
        pairs += [{"set": "ladders", "hard": f"book:{a}", "easy": f"book:{b}", "group": work, "title": f"{work} {a}>{b}"}
                  for a, b in zip(keys, keys[1:])]
    for p in pairs:
        p["raw_hard"], p["raw_easy"] = raw.get(p["hard"]), raw.get(p["easy"])
    for name in out:
        out[name] = [it for it in out[name] if it["raw"] and _components(it["raw"]) is not None]
    pairs = [p for p in pairs if p["raw_hard"] and p["raw_easy"]
             and _components(p["raw_hard"]) is not None and _components(p["raw_easy"]) is not None]
    return out, pairs


def _components(raw: dict) -> list[float] | None:
    dims = score.dimensions_from_anchors(raw, "en", score.config("en")["anchors"], score.dimension_measures("en"))
    return [dims[n] for n in NAMES] if all(n in dims for n in NAMES) else None


# ---------- splits ----------

def _splits(data: dict, pairs: list[dict]) -> dict:
    """{text id or pair group: split}: 60/20/20 per dataset, stratified by label, related texts together."""
    parent: dict[str, str] = {}

    def find(x):
        while parent.setdefault(x, x) != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    def union(a, b):
        parent[find(a)] = find(b)

    for its in data.values():
        for it in its:
            find(it["id"])
            if it.get("group"):
                union(it["id"], f"group:{it['group']}")
    for p in pairs:
        union(p["hard"], f"work:{p['group']}")
        union(p["easy"], f"work:{p['group']}")
    split: dict[str, str] = {}
    rng = random.Random(13)
    units = {name: [(p["hard"], 0.0) for p in pairs if p["set"] == name] for name in PAIR_SETS}
    units.update({name: [(it["id"], it["label"]) for it in its] for name, its in data.items()})
    for name in sorted(units, key=lambda n: len(units[n])):  # small sets first, so each gets all three splits
        by_unit: dict[str, list[float]] = {}
        for key, label in units[name]:
            by_unit.setdefault(find(key), []).append(label)
        free = [(statistics.median(v), rng.random(), u) for u, v in by_unit.items() if u not in split]
        if name == "clear":  # CLEAR keeps its own test split; validation comes out of its train part
            for it in data["clear"]:
                u = find(it["id"])
                split[u] = "test" if it["clear_split"] == "test" else ("val" if rng.random() < 0.25 else "train")
            continue
        for i, (_, _, u) in enumerate(sorted(free)):  # sorted by label: every label stratum spreads over splits
            split[u] = SPLIT_PATTERN[i % len(SPLIT_PATTERN)]
    return {k: split[find(k)] for k in parent}


# ---------- fit ----------

def _matrices(data, pairs, split_of, which: set[str]):
    rows = {name: [(np.array(_components(it["raw"])), it["label"], it) for it in its if split_of[it["id"]] in which]
            for name, its in data.items()}
    prs = {name: [(np.array(_components(p["raw_hard"])) - np.array(_components(p["raw_easy"])), p)
                  for p in pairs if p["set"] == name and split_of[p["hard"]] in which] for name in PAIR_SETS}
    return rows, prs


def _lines(w, rows, prs) -> dict:
    lines = {}
    for name, rs in rows.items():
        if len(rs) < 3:
            continue
        s = np.array([c @ w for c, _, _ in rs])
        y = np.array([lab for _, lab, _ in rs])
        b, a = np.polyfit(s, y, 1)
        lines[name] = {"a": float(a), "b": float(b), "sd": float(y.std()) or 1.0, "n": len(rs)}
    for name, ps in prs.items():
        if ps:
            d = np.array([dc @ w for dc, _ in ps])
            lines[name] = {"a": 0.0, "b": float(d.sum() / (d @ d)) if d @ d > 0 else 0.0, "sd": 1.0, "n": len(ps)}
    return lines


def fit(rows, prs, gamma: float, iters: int = 60, length_cap: float = 1.0) -> tuple[np.ndarray, dict]:
    """Weights (sum 1, each >= MIN_WEIGHT) and per-dataset lines, fitted in turns."""
    cfg_w = {"length": score.LENGTH_WEIGHT, **score.config("en")["weights"]}
    w = np.array([cfg_w.get(n, MIN_WEIGHT) for n in NAMES], float)
    w /= w.sum()
    for _ in range(iters):
        lines = _lines(w, rows, prs)
        A, t = [], []
        for name, line in lines.items():
            share = line["n"] ** (gamma - 1)  # gamma 0: each dataset counts equally; 1: each text counts equally
            b = max(line["b"], 1e-6)  # a flat or backward line gives that dataset no pull (and is reported)
            k = np.sqrt(share) / line["sd"]
            if name in PAIR_SETS:
                for dc, _ in prs[name]:
                    A.append(k * b * dc)
                    t.append(k * 1.0)
            else:
                for c, lab, _ in rows[name]:
                    A.append(k * b * c)
                    t.append(k * (lab - line["a"]))
        A, t = np.array(A), np.array(t)
        lam = 1e3 * np.abs(A).max()  # sum-to-1 as a stiff extra row
        sol = lsq_linear(np.vstack([A, lam * np.ones(len(NAMES))]), np.append(t, lam), bounds=(np.full(len(NAMES), MIN_WEIGHT),
                         np.array([length_cap if n == "length" else 1.0 for n in NAMES])))
        new = sol.x / sol.x.sum()
        if np.abs(new - w).max() < 1e-6:
            w = new
            break
        w = new
    return w, _lines(w, rows, prs)


def evaluate(w, rows, prs) -> dict:
    out = {}
    for name, rs in rows.items():
        if len(rs) >= 3:
            s, y = [c @ w for c, _, _ in rs], [lab for _, lab, _ in rs]
            out[name] = {"n": len(rs), "spearman": round(float(spearmanr(s, y).statistic), 3)}
    for name, ps in prs.items():
        if ps:
            out[name] = {"n": len(ps), "pairs_right": round(float(np.mean([dc @ w > 0 for dc, _ in ps])), 3)}
    return out


def _mean_quality(ev: dict) -> float:
    return statistics.fmean(v.get("spearman", v.get("pairs_right", 0) * 2 - 1) for v in ev.values())


def _weights_vector(cfg_weights: dict) -> np.ndarray | None:
    """An existing calibration as a weight vector over NAMES (None for the old 8-dimension weights)."""
    if "aoa" not in cfg_weights:
        return None
    w = np.array([{"length": score.LENGTH_WEIGHT, **cfg_weights}.get(n, 0.0) for n in NAMES], float)
    return w / w.sum()


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--dry-run", action="store_true", help="fit and report, but don't write weights.json")
    p.add_argument("--workers", type=int, default=2)
    args = p.parse_args()
    data, pairs = _items(args.workers)
    split_of = _splits(data, pairs)
    tr, trp = _matrices(data, pairs, split_of, {"train"})
    va, vap = _matrices(data, pairs, split_of, {"val"})
    te, tep = _matrices(data, pairs, split_of, {"test"})
    print("texts per split:", {n: [len(r[n]) for r in (tr, va, te)] for n in data} |
          {n: [len(r[n]) for r in (trp, vap, tep)] for n in PAIR_SETS})
    # validation picks how much each dataset counts
    tried = {}
    for gamma in (0.0, 0.25, 0.5, 1.0):
        w, _ = fit(tr, trp, gamma, length_cap=LENGTH_CAP)
        tried[gamma] = (round(_mean_quality(evaluate(w, va, vap)), 4), w)
        print(f"  share exponent {gamma}: mean validation quality {tried[gamma][0]}")
    gamma = max(tried, key=lambda g: tried[g][0])
    # final fit on train + validation, read the test once
    trva, trvap = _matrices(data, pairs, split_of, {"train", "val"})
    w, lines = fit(trva, trvap, gamma, length_cap=LENGTH_CAP)
    old = _weights_vector(score.config("en")["weights"])
    # stretch: the easiest 1% of every text we have (labelled ones and the scored library) -> 2, the hardest 1% -> 98
    from . import cli, store
    library = [b["raw"] for src in ("local", "standard-ebooks", "gutenberg")
               for b in store.load(cli.LIBRARY, src).values() if b.get("lang") == "en"]
    every = [float(np.array(c) @ w) for r in [it["raw"] for its in data.values() for it in its] + library
             if (c := _components(r)) is not None]
    stretch = {"from": [round(float(np.percentile(every, 1)), 3), round(float(np.percentile(every, 99)), 3)],
               "to": [2, 98], "what": f"1st and 99th percentile of {len(every)} texts (labelled + library) -> 2 and 98"}
    report = {"gamma": gamma, "weights": {n: round(float(v), 4) for n, v in zip(NAMES, w)},
              "lines": {n: {k: round(v, 4) for k, v in ln.items()} for n, ln in lines.items()}, "stretch": stretch,
              "test": evaluate(w, te, tep), "test_clear_only_weights": evaluate(old, te, tep) if old is not None else None,
              "validation": {str(g): q for g, (q, _) in tried.items()}}
    OUT.mkdir(parents=True, exist_ok=True)
    with open(OUT / "rows.csv", "w", newline="", encoding="utf-8") as f:
        wr = csv.writer(f)
        wr.writerow(["dataset", "split", "id", "title", "label", "label_name", "target_score", "score"])
        for name, its in data.items():
            ln = lines.get(name)
            for it in its:
                s = score.stretch(float(np.array(_components(it["raw"])) @ w), {"stretch": stretch})
                tgt = score.stretch((it["label"] - ln["a"]) / ln["b"], {"stretch": stretch}) if ln and ln["b"] > 0 else ""
                lab_name = CEFR_NAMES.get(it["label"], "") if name in ("cambridge", "elg") else ""
                wr.writerow([name, split_of[it["id"]], it["id"], str(it.get("title", ""))[:60], it["label"], lab_name,
                             round(tgt, 2) if tgt != "" else "", round(s, 2)])
    (OUT / "report.json").write_text(json.dumps(report, indent=1))
    print(json.dumps({k: v for k, v in report.items() if k != "validation"}, indent=1))
    if not args.dry_run:
        cfg = score.config("en")
        cfg = {**cfg, "weights": report["weights"], "stretch": stretch,
               "joint": {k: v for k, v in report.items() if k not in ("weights", "stretch")}}
        calibrate._write("en", cfg)
        score.config.cache_clear()
        print(f"wrote weights.json; rescored {calibrate.rescore_library('en')} saved English books")


if __name__ == "__main__":
    main()
