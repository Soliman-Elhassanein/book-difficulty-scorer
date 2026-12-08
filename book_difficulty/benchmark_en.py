"""English benchmark: does the book score rank texts in the same order as learners and teachers do?

  uv run python -m book_difficulty.benchmark_en                                   # score with weights.json
  uv run python -m book_difficulty.benchmark_en --compare results/benchmark/weights-en-v5.json

Four sets, each with its own difficulty label (the truth), compared with our book score (the model):

  onestop     OneStopEnglish parallel news articles (Elementary / Intermediate / Advanced, same content)
  cambridge   331 Cambridge exam reading passages (UniversalCEFR, A2-C2)
  elg         300 balanced UniversalCEFR English passages across heterogeneous sources (A1-C2)
  clear_test  988 held-out CLEAR passages with Info vs Lit category bias breakdown
  books       38 well-known whole books in 4 tiers, from picture books to the hardest classics (Project Gutenberg)
  mcguffey    the 7 McGuffey Eclectic Readers, Primer to Sixth: a graded school ladder (Project Gutenberg)
  versions    same content, two versions: an original vs its children's retelling, or an old verse translation vs
              a plain prose one. The order is known (see VERSION_PAIRS); confidence A or B, both judged
  ladders     every English translation of the Iliad, Odyssey, Divine Comedy and Aeneid, in an expected order
              that is a matter of taste (confidence C): reported, not judged

Sources download to data/benchmark/ on first run; texts are measured once and cached in
results/benchmark/, so scoring with new weights is instant.
"""
import argparse
import csv
import http.client
import json
import multiprocessing as mp
import random
import re
import statistics
import time
import urllib.request
import zipfile
from pathlib import Path

from . import benchmark, calibrate, pipeline, score

ROOT = Path(__file__).resolve().parent.parent
DIR = ROOT / "results" / "benchmark"  # measures, reports
SRC = ROOT / "data" / "benchmark"     # downloaded benchmark sets
SOURCES = {
    "onestop.zip": "https://github.com/nishkalavallabhi/OneStopEnglishCorpus/archive/refs/heads/master.zip",
    "cambridge_exams.json": "https://huggingface.co/datasets/UniversalCEFR/cambridge_exams_en/resolve/main/cambridge_exams.json",
    "elg_cefr_en.json": "https://huggingface.co/datasets/UniversalCEFR/elg_cefr_en/resolve/main/elg-cefr-en.json",
}
CEFR = {"A1": 1.0, "A1+": 1.5, "A2": 2.0, "A2+": 2.5, "B1": 3.0, "B1+": 3.5, "B2": 4.0, "B2+": 4.5, "C1": 5.0, "C2": 6.0}
ONESTOP_LEVELS = [("Ele-Txt/", "ele", 1.0), ("Int-Txt/Int-Txt/", "int", 2.0), ("Adv-Txt/", "adv", 3.0)]
ONESTOP_HEADER = re.compile(r"^(?:elementary|intermediate|advanced)\s*$", re.IGNORECASE)
ELG_MAX = 300
GUTENBERG_TXT = "https://www.gutenberg.org/cache/epub/{0}/pg{0}.txt"
# Whole books whose difficulty is not in doubt. Tier: 1 picture books and first readers, 2 children's books,
# 3 ordinary adult novels, 4 famously hard (dense philosophy, experimental or archaic language).
BOOK_TIERS = {
    1: {14642: "McGuffey's Eclectic Primer", 14640: "McGuffey's First Reader", 14838: "The Tale of Peter Rabbit",
        14407: "The Tale of Benjamin Bunny", 14872: "The Tale of Squirrel Nutkin", 18735: "The Little Red Hen",
        18155: "The Story of the Three Little Pigs"},
    2: {11757: "The Velveteen Rabbit", 19994: "The Aesop for Children", 67098: "Winnie-the-Pooh",
        55: "The Wonderful Wizard of Oz", 271: "Black Beauty", 14668: "McGuffey's Second Reader",
        14766: "McGuffey's Third Reader"},
    3: {75201: "A Farewell to Arms", 67138: "The Sun Also Rises", 64317: "The Great Gatsby", 120: "Treasure Island",
        1342: "Pride and Prejudice", 514: "Little Women"},
    4: {15396: "Tender Buttons", 75170: "The Sound and the Fury", 4280: "The Critique of Pure Reason",
        3800: "Spinoza's Ethics", 10615: "Locke's Essay Concerning Humane Understanding, vol. 1",
        10800: "The Anatomy of Melancholy", 4264: "The Golden Bowl", 1079: "Tristram Shandy", 20: "Paradise Lost",
        4300: "Ulysses", 1051: "Sartor Resartus", 6930: "The Faerie Queene, vol. 1"},
}
# Same content, two versions: (harder Gutenberg id, easier id, confidence, what). Fixed before any was scored.
# A: one version was made easier on purpose (a children's retelling) or is plainly so (Elizabethan or Augustan verse
#    vs modern prose); B: very likely, but the easier text may keep some of the original's language.
VERSION_PAIRS = [
    (6930, 79406, "A", "Faerie Queene vol. 1 vs Mary Macleod, Stories from the Faerie Queene"),
    (6930, 41350, "A", "Faerie Queene vol. 1 vs Jeanie Lang, Stories from the Faerie Queen, Told to the Children"),
    (6930, 35161, "A", "Faerie Queene vol. 1 vs Sophia MacLehose, Tales from Spenser"),
    (100, 573, "A", "Shakespeare, Complete Works vs Lamb, Tales from Shakespeare"),
    (100, 1430, "A", "Shakespeare, Complete Works vs Nesbit, Beautiful Stories from Shakespeare"),
    (2199, 43993, "A", "Iliad (Butler prose) vs Havell, Stories from the Iliad"),
    (2199, 68127, "A", "Iliad (Butler prose) vs Jeanie Lang, Stories from the Iliad, Told to the Children"),
    (1727, 13725, "A", "Odyssey (Butler prose) vs Havell, Stories from the Odyssey"),
    (996, 55106, "A", "Don Quixote (Ormsby) vs Don Quixote Retold by Judge Parry"),
    (1251, 22396, "A", "Le Morte d'Arthur vol. 1 vs Gilbert, King Arthur's Knights Re-told for Boys & Girls"),
    (1251, 25654, "A", "Le Morte d'Arthur vol. 1 vs Macgregor, Stories of King Arthur's Knights, Told to the Children"),
    (1251, 15551, "A", "Le Morte d'Arthur vol. 1 vs Clay, Stories from Le Morte D'Arthur and the Mabinogion"),
    (1251, 22053, "A", "Le Morte d'Arthur vol. 1 vs Cutler, Stories of King Arthur and His Knights"),
    (521, 67907, "A", "Robinson Crusoe vs Robinson Crusoe, Told to the Children"),
    (271, 11860, "A", "Black Beauty vs Black Beauty, Young Folks' Edition"),
    (2383, 43984, "B", "Canterbury Tales (Purves) vs Chaucer for Children (quotes Chaucer's Middle English)"),
    (10800, 79662, "B", "Anatomy of Melancholy vs The Gist of Burton's Anatomy of Melancholy (condensed, Burton's words)"),
    (51355, 2199, "A", "Iliad: Chapman 1611 verse vs Butler 1898 prose"),
    (6130, 2199, "A", "Iliad: Pope 1720 couplets vs Butler 1898 prose"),
    (48895, 1727, "A", "Odyssey: Chapman 1614 verse vs Butler 1900 prose"),
    (3160, 1727, "A", "Odyssey: Pope 1725 couplets vs Butler 1900 prose"),
    (8800, "norton", "A", "Divine Comedy: Cary 1814 blank verse vs Norton 1891 prose"),
    (228, 61596, "A", "Aeneid: Dryden 1697 couplets vs Humphries 1951 modern verse"),
]
# Every English translation we have, in the order we expect (hardest first): taste, so reported only.
LADDERS = {
    "Iliad": [51355, 6130, 6150, 3059, 2199],      # Chapman, Pope, Derby, Lang/Leaf/Myers, Butler
    "Odyssey": [48895, 3160, 24269, 1728, 1727],   # Chapman, Pope, Cowper, Butcher & Lang, Butler
    "Divine Comedy": [8800, 1004, "norton"],       # Cary, Longfellow, Norton
    "Aeneid": [228, 22456, 61596],                 # Dryden, Mackail, Humphries
}
COMBINED = {"norton": [1995, 1996, 1997]}  # Norton's Dante comes in three volumes
# Editions whose editors' footnotes are 2-24% of the file: drop those note paragraphs ("[12] ...")
STRIP_NOTES = {6130, 1727, 43984, 1995, 1996, 1997, 48895, 24269}
FOOTNOTE = re.compile(r"(?ms)^\s*\[(?:Footnote|Note|\d+)[^\]]{0,10}[:\]].*?(?=\n\s*\n|\Z)")
MCGUFFEY = {14642: (0, "Primer"), 14640: (1, "First Reader"), 14668: (2, "Second Reader"), 14766: (3, "Third Reader"),
            14880: (4, "Fourth Reader"), 15040: (5, "Fifth Reader"), 16751: (6, "Sixth Reader")}


def _get(name: str) -> Path:
    path = SRC / name
    if not path.exists():
        SRC.mkdir(parents=True, exist_ok=True)
        print(f"downloading {name} ...")
        tmp = path.with_suffix(".tmp")
        req = urllib.request.Request(SOURCES[name], headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=60) as r:
            tmp.write_bytes(r.read())
        tmp.replace(path)
    return path


def _onestop() -> list[dict]:
    """OneStopEnglish matched articles across Elementary, Intermediate, and Advanced."""
    by_folder: dict[str, dict[str, str]] = {f: {} for f, _, _ in ONESTOP_LEVELS}
    with zipfile.ZipFile(_get("onestop.zip")) as z:
        for member in z.namelist():
            for folder, tag, _ in ONESTOP_LEVELS:
                marker = f"/Texts-SeparatedByReadingLevel/{folder}"
                if member.lower().endswith(".txt") and member.partition(marker)[2] and "/" not in member.partition(marker)[2]:
                    fname = member.rsplit("/", 1)[-1]
                    stem = re.sub(rf"-{tag}\.txt$", "", fname, flags=re.IGNORECASE)
                    by_folder[folder][stem.lower()] = member
        common = sorted(set.intersection(*(set(m) for m in by_folder.values())))
        out = []
        for key in common:
            for folder, tag, lvl in ONESTOP_LEVELS:
                raw = z.read(by_folder[folder][key]).decode("utf-8", errors="ignore").lstrip("\ufeff")
                lines = raw.splitlines()
                if lines and ONESTOP_HEADER.match(lines[0].strip()):
                    lines = lines[1:]
                out.append({
                    "id": f"onestop:{key}:{tag}",
                    "text": "\n".join(lines).strip(),
                    "label": lvl,
                    "group": key,
                    "title": key,
                })
    return out


def _cambridge() -> list[dict]:
    rows = json.loads(_get("cambridge_exams.json").read_text(encoding="utf-8"))
    out = []
    for i, r in enumerate(rows):
        lvl = CEFR.get(r.get("cefr_level", ""))
        text = r.get("text", "")
        if lvl is not None and len(text.split()) >= 20:
            out.append({"id": f"cambridge:{i}", "text": text, "label": lvl, "title": str(r.get("title", ""))[:40]})
    return out


def _elg() -> list[dict]:
    rows = json.loads(_get("elg_cefr_en.json").read_text(encoding="utf-8"))
    eligible = []
    for i, r in enumerate(rows):
        lvl = CEFR.get(r.get("cefr_level", ""))
        text = r.get("text", "")
        if lvl is not None and len(text.split()) >= 80:
            eligible.append((lvl, i, r))
    eligible.sort(key=lambda x: (x[0], x[1]))
    if len(eligible) > ELG_MAX:
        idx = [round(k * (len(eligible) - 1) / (ELG_MAX - 1)) for k in range(ELG_MAX)]
        eligible = [eligible[k] for k in idx]
    return [{"id": f"elg:{i}", "text": r["text"], "label": lvl, "title": str(r.get("title", ""))[:40]}
            for lvl, i, r in eligible]


def _clear_test() -> list[dict]:
    import pandas as pd
    df = pd.read_excel(calibrate._download(calibrate.CLEAR_URL, "clear.xlsx"))
    rng = random.Random(7)
    out = []
    for r in df.itertuples():
        if rng.random() < 0.2:
            out.append({
                "id": f"clear:{r.ID}",
                "clear_id": str(r.ID),
                "text": r.Excerpt,
                "label": -float(r.BT_easiness),
                "categ": str(r.Categ),
                "title": str(r.Title)[:40],
            })
    return out


def _gutenberg(book_id: int) -> str:
    """A Project Gutenberg book's text, without the licence header and footer."""
    from . import extract
    path = SRC / "gutenberg" / f"{book_id}.txt"
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        print(f"downloading Gutenberg #{book_id} ...")
        req = urllib.request.Request(GUTENBERG_TXT.format(book_id), headers={"User-Agent": "Mozilla/5.0"})
        for attempt in range(5):  # the connection sometimes drops mid-file
            try:
                with urllib.request.urlopen(req, timeout=120) as r:
                    data = r.read()
                break
            except (OSError, http.client.HTTPException):
                if attempt == 4:
                    raise
                time.sleep(2 ** attempt)
        tmp = path.with_suffix(".part")
        tmp.write_bytes(data)
        tmp.replace(path)  # never leave half a book behind
    return extract._clean_txt(path.read_text(encoding="utf-8", errors="ignore"))


def _text(key) -> str:
    """A version's text: one Gutenberg book, or several volumes joined; editors' footnotes dropped where listed."""
    parts = []
    for gid in COMBINED.get(key, [key]):
        text = _gutenberg(gid)
        parts.append(FOOTNOTE.sub("", text) if gid in STRIP_NOTES else text)
    return "\n\n".join(parts)


def _versions() -> list[dict]:
    """Each pair is its own group: harder text labelled 1, easier 0."""
    out = []
    for hard, easy, conf, what in VERSION_PAIRS:
        for key, label in ((hard, 1.0), (easy, 0.0)):
            out.append({"id": f"book:{key}", "text": _text(key), "label": label, "group": f"{hard}>{easy}",
                        "confidence": conf, "title": what.split(" vs ")[label == 0.0] if " vs " in what else str(key),
                        "pair": what})
    return out


def _ladders() -> list[dict]:
    return [{"id": f"book:{key}", "text": _text(key), "label": float(len(keys) - i), "group": work,
             "title": f"{work} #{key}"} for work, keys in LADDERS.items() for i, key in enumerate(keys)]


def _books() -> list[dict]:
    return [{"id": f"book:{gid}", "text": _gutenberg(gid), "label": float(tier), "title": title}
            for tier, books in BOOK_TIERS.items() for gid, title in books.items()]


def _mcguffey() -> list[dict]:
    return [{"id": f"book:{gid}", "text": _gutenberg(gid), "label": float(level), "title": f"McGuffey {name}"}
            for gid, (level, name) in MCGUFFEY.items()]


SETS = {"onestop": _onestop, "cambridge": _cambridge, "elg": _elg, "clear_test": _clear_test,
        "books": _books, "mcguffey": _mcguffey, "versions": _versions, "ladders": _ladders}
BOOK_SETS = {"books", "mcguffey", "ladders"}  # few long texts: list each one in the report


def _measure(item: dict):
    import torch
    torch.set_num_threads(2)
    try:
        raw = score.raw_measures(pipeline.sentences([("", item["text"])], "en"))
        return item["id"], {k: v for k, v in raw.items() if k != "coverage"}
    except ValueError:
        return item["id"], None


def measure(items: list[dict], workers: int) -> dict:
    import torch
    if workers > 2 and torch.cuda.is_available():
        workers = 2
    DIR.mkdir(parents=True, exist_ok=True)
    path = DIR / f"measures-en-v{score.VERSION['en']}.json"
    done = json.loads(path.read_text()) if path.exists() else {}
    cal_path = calibrate.MEASURES / f"measures-en-v{score.VERSION['en']}.json"
    if cal_path.exists():
        cal = json.loads(cal_path.read_text())
        for it in items:
            if it["id"] not in done and "clear_id" in it and it["clear_id"] in cal:
                done[it["id"]] = cal[it["clear_id"]]
    todo = list({it["id"]: it for it in items if it["id"] not in done}.values())  # a text can be in several sets
    if todo:
        print(f"measuring {len(todo)} texts with {workers} workers ...")
        pool = mp.get_context("spawn").Pool(workers) if workers > 1 else None
        try:
            results = pool.imap_unordered(_measure, todo) if pool else map(_measure, todo)
            for i, (key, raw) in enumerate(results, 1):
                done[key] = raw
                if i % 50 == 0 or i == len(todo):
                    print(f"  {i}/{len(todo)}")
                    path.write_text(json.dumps(done, ensure_ascii=False))
        finally:
            if pool:
                pool.close()
                pool.join()
    return done


def book_score(raw: dict, cfg: dict, length: bool = True, neural: bool = True) -> float:
    """Book score from raw measures under one English calibration (supports v5 and v6)."""
    anchors = cfg["anchors"]
    if "aoa" in cfg["weights"]:  # v8+: a weight per measure
        mapping = score.dimension_measures("en")
    else:
        mapping = score.dimension_measures("en_groups") if "zipf_cont" in anchors else score.DIMENSIONS
    dims = score.dimensions_from_anchors(raw, "en", anchors, mapping)
    if not neural:
        for k in score.NEURAL:
            dims.pop(k, None)
    weights = {"length": score.LENGTH_WEIGHT, **cfg["weights"]}  # a fitted length weight wins over the default
    if not length:
        weights["length"] = 0
    used = {k: w for k, w in weights.items() if k in dims and w > 0}
    return score.stretch(sum(dims[k] * w for k, w in used.items()) / sum(used.values()), cfg)


TRUTH = {
    "onestop": ("level within same news article (1=Elementary, 2=Intermediate, 3=Advanced)",
                lambda x: {1: "Elementary", 2: "Intermediate", 3: "Advanced"}[round(x)]),
    "cambridge": ("CEFR level (Cambridge exams, 2=A2 .. 6=C2)", lambda x: f"CEFR {x:g}"),
    "elg": ("CEFR level (UniversalCEFR ELG, 1=A1 .. 6=C2)", lambda x: f"CEFR {x:g}"),
    "clear_test": ("CLEAR BT difficulty (-BT_easiness, quartile)", lambda x: f"bin {int(max(0, min(4, (x + 1.5) // 0.9)))}"),
    "books": ("tier (1 picture books, 2 children's, 3 ordinary adult novels, 4 famously hard)",
              lambda x: {1: "1 picture books", 2: "2 children's", 3: "3 adult novels", 4: "4 famously hard"}[round(x)]),
    "mcguffey": ("McGuffey reader (0 = Primer .. 6 = Sixth Reader)", lambda x: f"Reader {x:g}"),
    "versions": ("same content: 1 = the harder version, 0 = the easier one (pairs judged within each pair)",
                 lambda x: "harder version" if x else "easier version"),
    "ladders": ("translations of one work, expected order (higher = expected harder; taste, not judged)",
                lambda x: f"expected rank {x:g}"),
}


def main() -> None:
    import numpy as np
    import torch
    from scipy.stats import pearsonr
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--compare", type=Path, help="an older weights.json to score the same texts with")
    p.add_argument("--sets", nargs="+", choices=list(SETS), default=list(SETS))
    p.add_argument("--workers", type=int, default=1 if torch.cuda.is_available() else 6)
    args = p.parse_args()
    items = {name: SETS[name]() for name in args.sets}
    raws = measure([it for its in items.values() for it in its], args.workers)
    configs = {"now": score.config("en")}
    if args.compare:
        configs = {"before": json.loads(args.compare.read_text(encoding="utf-8"))["en"], **configs}
    models = {
        "sentence length only": lambda raw: raw["sentence_len"],
        **{f"model {c}": (lambda raw, cfg=cfg: book_score(raw, cfg)) for c, cfg in configs.items()},
        "model now (no neural)": lambda raw: book_score(raw, configs["now"], neural=False),
        "model now, without length": lambda raw: book_score(raw, configs["now"], length=False),
    }
    names = list(models)
    summary = [
        "# English benchmark: truth vs model", "",
        "Truth is each text's human label. **Pairs in order**: share of pairs with different truth labels ranked "
        "in the same order (50% = coin toss, 100% = perfect; within-article for OneStopEnglish). "
        "**rho**: Spearman rank correlation.", "",
        "| Set | Texts | " + " | ".join(f"{m}: pairs in order / rho" for m in names) + " |",
        "|---|---|" + "---|" * len(names),
    ]
    details, rows = [], []
    for name, its in items.items():
        scored = [it for it in its if raws.get(it["id"])]
        truth = [it["label"] for it in scored]
        groups = [it["group"] for it in scored] if scored and "group" in scored[0] else None
        preds = {m: [f(raws[it["id"]]) for it in scored] for m, f in models.items()}
        summary.append(f"| {name} | {len(scored)} | " + " | ".join(
            f"{benchmark.pair_accuracy(preds[m], truth, groups):.0%} / {benchmark._rho(preds[m], truth, groups):+.2f}"
            for m in names) + " |")
        label, group_fn = TRUTH[name]
        model_names = [m for m in names if m.startswith("model")]
        details += [f"## {name}: truth = {label}", "",
                    "| Truth | Texts | " + " | ".join(f"mean score, {m}" for m in model_names) + " |",
                    "|---|---|" + "---|" * len(model_names)]
        by_truth: dict[str, list[int]] = {}
        for i, it in enumerate(scored):
            by_truth.setdefault(group_fn(it["label"]), []).append(i)
        for g, idx in sorted(by_truth.items(), key=lambda kv: statistics.fmean(truth[i] for i in kv[1])):
            details.append(f"| {g} | {len(idx)} | " + " | ".join(
                f"{statistics.fmean(preds[m][i] for i in idx):.1f}" for m in model_names) + " |")
        details.append("")
        if name == "versions":
            m0 = "model now"
            score_of = {it["id"]: preds[m0][i] for i, it in enumerate(scored)}
            details += ["| Pair | Confidence | Harder version | Easier version | Gap | Right order? |",
                        "|---|---|---|---|---|---|"]
            gaps = {"A": [], "B": []}
            for hard, easy, conf, what in VERSION_PAIRS:
                h, e = score_of.get(f"book:{hard}"), score_of.get(f"book:{easy}")
                if h is None or e is None:
                    continue
                gaps[conf].append(h - e)
                mark = "yes" if h - e >= 2 else ("near tie" if h > e else "**no**")
                details.append(f"| {what} | {conf} | {h:.1f} | {e:.1f} | {h - e:+.1f} | {mark} |")
            for conf, g in gaps.items():
                if g:
                    details.append(f"\n**Confidence {conf}:** {sum(x > 0 for x in g)}/{len(g)} pairs in order, "
                                   f"mean gap {statistics.fmean(g):+.1f} points, "
                                   f"{sum(0 < x < 2 for x in g)} near ties (< 2 points).")
            details.append("")
        if name in BOOK_SETS:
            m0 = model_names[-1] if len(model_names) == 1 else "model now"
            details += [f"| Book | Truth | {m0} |", "|---|---|---|"]
            for i in sorted(range(len(scored)), key=lambda i: preds[m0][i]):
                details.append(f"| {scored[i]['title']} | {group_fn(truth[i])} | {preds[m0][i]:.1f} |")
            details.append("")
        if groups:
            overall = [f"{m}: {benchmark.pair_accuracy(preds[m], truth):.0%} / {benchmark._rho(preds[m], truth, None):+.2f}"
                       for m in names]
            details += ["Across all articles (ungrouped): " + ", ".join(overall) + ".", ""]
        if name == "clear_test":
            details += ["Pearson r / Info-Lit bias (pred_z - target_z):", ""]
            ys = np.array(truth)
            yz = (ys - ys.mean()) / (ys.std() or 1.0)
            is_info = np.array([it.get("categ") == "Info" for it in scored])
            is_lit = np.array([it.get("categ") == "Lit" for it in scored])
            for m in names:
                pv = np.array(preds[m])
                pz = (pv - pv.mean()) / (pv.std() or 1.0)
                bias = float((pz - yz)[is_info].mean() - (pz - yz)[is_lit].mean())
                r = float(pearsonr(pv, ys).statistic)
                details.append(f"- {m}: r = {r:+.3f}, Info bias = {bias:+.3f} SD")
            details.append("")
        for i, it in enumerate(scored):
            rows.append({"set": name, "id": it["id"], "title": it.get("title", ""), "truth": it["label"],
                         **{m: round(preds[m][i], 2) for m in names}})
    report = "\n".join(summary + ["", "If the model is right, the mean score climbs as the truth level rises.", ""] + details)
    print("\n" + report)
    (DIR / "report-en.md").write_text(report, encoding="utf-8")
    with open(DIR / "texts-en.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    print(f"\nwrote {DIR / 'report-en.md'} and {DIR / 'texts-en.csv'}")


if __name__ == "__main__":
    main()
