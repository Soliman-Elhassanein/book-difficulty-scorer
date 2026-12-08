"""Arabic benchmark: does the book score rank texts in the same order as people and school grades do?

  uv run python -m book_difficulty.benchmark                                   # score with weights.json
  uv run python -m book_difficulty.benchmark --compare results/benchmark/weights-before.json

Six sets, each with its own difficulty label (the truth), compared with our book score (the model):

  emarati   35 UAE school textbooks, grades 1-12 (their BAREC documents joined per book)
  dares     Saudi school passages (DARES 2.0), grades 1-12, joined per subject and grade
  gloss     MSA reading passages for adult learners (DLIFLC GLOSS via Khallaf & Sharoff), CEFR A1.1-B2
  araeye    92 book excerpts, MSA and Classical (AraEyebility), rated Easy / Medium / Difficult
  hindawi   whole Hindawi books (first 12,000 words), labelled with BAREC's mean level for that book
  classical 62 classical books in 13 sciences (OpenITI), labelled with their step on the traditional study
            ladder (nahw: Qatr al-Nada, then Shudhur, then the Alfiyya, then Mughni); compared within a science

It also scores 28 matn/sharh/hashiya and original/mukhtasar pairs on the same content. These have no truth:
a sharh comes later in study but is written to explain its matn, so the report only shows which reads harder.
The ladders and pairs are in classical_benchmark.json (sources: doc/research/raw/classical-*.md).

Only emarati and hindawi share texts with the BAREC calibration data, and their labels (grade, a whole
book's level) are not what the weights were fitted to. Sources download to data/benchmark/ on first
run; texts are measured once and cached in results/benchmark/, so scoring with new weights is instant.
"""
import argparse
import json
import multiprocessing as mp
import re
import statistics
import urllib.request
from pathlib import Path

from . import calibrate, pipeline, score

ROOT = Path(__file__).resolve().parent.parent
DIR = ROOT / "results" / "benchmark"  # measures, reports
SRC = ROOT / "data" / "benchmark"     # downloaded benchmark sets
SOURCES = {
    "dares2.csv": "https://raw.githubusercontent.com/ArabicNLP-UK/DARES-Readability-Dataset/main/"
                  "data/readability/DARES2.0/Annotated_Paper_Dataset.csv",
    "gloss.csv": "https://raw.githubusercontent.com/Nouran-Khallaf/Arabic-Readability-Corpus/main/Gloss_corpus.csv",
    "araeye_texts.zip": "https://dataverse.harvard.edu/api/access/datafile/10519317",
    "araeye_features.zip": "https://dataverse.harvard.edu/api/access/datafile/10519314",
    "hindawi-0.arrow": "https://huggingface.co/datasets/mohres/The_Arabic_E-Book_Corpus/resolve/main/data-00000-of-00002.arrow",
    "hindawi-1.arrow": "https://huggingface.co/datasets/mohres/The_Arabic_E-Book_Corpus/resolve/main/data-00001-of-00002.arrow",
}
CEFR = ["A1.1", "A1.2", "A2", "B1.1", "B1.2", "B2"]
JOIN_WORDS = 1500     # DARES passages are ~70 words; join them into texts long enough to measure
GLOSS_WORDS = 400     # GLOSS sentences joined per level, in their original order
PER_LABEL = 6         # at most this many joined texts per DARES grade / GLOSS level
HINDAWI_BOOKS = 40
HINDAWI_WORDS = 12_000
OPENITI_META = ("https://raw.githubusercontent.com/OpenITI/kitab-metadata-automation/master/output/"
                "OpenITI_Github_clone_metadata_light.csv")
SAMPLES, SAMPLE_WORDS = 6, 2000  # long classical books: six 2,000-word stretches spread through the book
CLASSICAL = Path(__file__).with_name("classical_benchmark.json")
SLICE_BYTES = 40_000  # one slice of a large OpenITI file: comfortably over SAMPLE_WORDS words of Arabic
SLICE_SEP = "\n\u241e\n"  # between slices in a cached .slices file


def _get(name: str) -> Path:
    path = SRC / name
    if not path.exists():
        SRC.mkdir(parents=True, exist_ok=True)
        print(f"downloading {name} ...")
        urllib.request.urlretrieve(SOURCES[name], path)
    return path


def _chunks(texts: list[str], size: int):
    buf, n = [], 0
    for t in texts:
        buf.append(t)
        n += len(t.split())
        if n >= size:
            yield "\n".join(buf)
            buf, n = [], 0


def _emarati() -> list[dict]:
    import pandas as pd
    df = pd.concat(pd.read_parquet(calibrate._download(calibrate.BAREC_URL.format(s), f"barec-{s}.parquet"))
                   for s in ("train", "dev", "test"))
    df = df[df.Source == "Emarati Curriculum"]
    out = []
    for book, g in df.groupby("Book", sort=False):
        grade = re.search(r"Grade (\d+)", book)
        if grade:
            out.append({"id": f"emarati:{book}", "text": "\n".join(g.Sentence), "label": int(grade.group(1))})
    return out


def _dares() -> list[dict]:
    import pandas as pd
    df = pd.read_csv(_get("dares2.csv"))
    df["grade"] = df["Fine-grained"].str[1:].astype(int)
    out = []
    for grade, g in df.sort_values("ID").groupby("grade"):
        texts = []
        for subject, s in g.groupby("English_Filename"):
            texts += [(subject, i, t) for i, t in enumerate(_chunks(list(s.Text.astype(str)), JOIN_WORDS))]
        texts.sort(key=lambda x: (x[1], x[0]))  # spread over subjects before taking a second text of one
        out += [{"id": f"dares:{grade}:{subj}:{i}", "text": t, "label": int(grade)} for subj, i, t in texts[:PER_LABEL]]
    return out


def _gloss() -> list[dict]:
    import pandas as pd
    df = pd.read_csv(_get("gloss.csv")).sort_values("ID")
    out = []
    for level in CEFR:
        texts = list(_chunks(list(df[df.CEFR.eq(level)].Sentence.astype(str)), GLOSS_WORDS))
        step = max(1, len(texts) // PER_LABEL)
        out += [{"id": f"gloss:{level}:{i}", "text": t, "label": CEFR.index(level) + 1}
                for i, t in enumerate(texts[::step][:PER_LABEL])]
    return out


def _araeye() -> list[dict]:
    import zipfile

    import pandas as pd
    for name in ("araeye_texts.zip", "araeye_features.zip"):
        with zipfile.ZipFile(_get(name)) as z:
            z.extractall(SRC, [m for m in z.namelist() if m.endswith(".xlsx") and not m.startswith("__MACOSX")])
    docs = pd.read_excel(SRC / "Corpus Texts/Corpus Paragraphs and Documents/MSA_and_CA_Full_Documents.xlsx")
    feats = pd.read_excel(SRC / "Text and Gaze Features/Clean_Claculated_Features_Paragraphs.xlsx")
    feats["doc"] = feats.Paragraph_Code.str.rsplit("_", n=1).str[0]
    feats["rating"] = feats.Readability_Level.map({"Easy": 1, "Medium": 2, "Difficult": 3})
    label = feats.groupby("doc")["rating"].mean()
    variety = feats.groupby("doc").Book_Language.first()
    return [{"id": f"araeye:{r.Document_Code}", "text": r.Document_Text, "label": float(label[r.Document_Code]),
             "variety": variety[r.Document_Code]} for r in docs.itertuples() if r.Document_Code in label]


def _hindawi() -> list[dict]:
    import pandas as pd
    import pyarrow as pa
    barec = pd.concat(pd.read_parquet(calibrate.CACHE / f"barec-{s}.parquet") for s in ("train", "dev", "test"))
    hindawi = barec[barec.Source == "Hindawi"].copy()
    # BAREC's titles are English, but its document names carry Hindawi's book number: BAREC_Hindawi_16479648_001
    hindawi["booknr"] = hindawi.Document.str.extract(r"Hindawi_(\d+)_")[0].astype(int)
    levels = hindawi.groupby("booknr").Readability_Level_19.mean().to_dict()
    books = []
    for name in ("hindawi-0.arrow", "hindawi-1.arrow"):
        with pa.memory_map(str(_get(name))) as f:
            for row in pa.ipc.open_stream(f).read_all().select(["booknr", "title", "text"]).to_pylist():
                if row["booknr"] in levels and len(row["text"].split()) >= 3000:
                    books.append({"id": f"hindawi:{row['booknr']}", "title": row["title"],
                                  "label": float(levels.pop(row["booknr"])),
                                  "text": " ".join(row["text"].split(" ")[:HINDAWI_WORDS])})
    books.sort(key=lambda b: b["label"])
    step = max(1, len(books) // HINDAWI_BOOKS)  # spread over the whole range of levels
    return books[::step][:HINDAWI_BOOKS]


def _openiti_versions() -> dict[str, tuple[str, str]]:
    """OpenITI book URI -> (version URI, download URL) of its primary version."""
    import pandas as pd
    path = SRC / "openiti" / "OpenITI_Github_clone_metadata_light.csv"
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        urllib.request.urlretrieve(OPENITI_META, path)
    meta = pd.read_csv(path, sep="\t", low_memory=False)
    meta = meta[meta.status == "pri"].drop_duplicates("book")
    return {r.book: (r.versionUri, r.url) for r in meta.itertuples()}


def _clean_openiti(raw: str) -> list[str]:
    """Plain words of an OpenITI mARkdown text (line breaks kept inside the words list as '\\n')."""
    raw = raw.split("#META#Header#End#", 1)[-1].replace("\n~~", " ")  # ~~ continues the line above
    raw = re.sub(r"PageV\w+P\d+|ms\d+|[A-Za-z0-9_#|~%@$]+", " ", raw)
    lines = [" ".join(line.split()) for line in raw.splitlines()]
    return "\n".join(line for line in lines if line).split(" ")


def _openiti_text(book: str, versions: dict) -> str:
    """A book's text without OpenITI markup, sampled to at most SAMPLES x SAMPLE_WORDS words.

    A large file is not downloaded whole (GitHub serves these slowly): only SAMPLES slices, evenly spread
    between 3% and 98% of the file, are fetched with HTTP range requests and cached as <version>.slices.
    """
    version, url = versions[book]
    path = SRC / "openiti" / "texts" / version
    sliced = path.with_name(version + ".slices")
    path.parent.mkdir(parents=True, exist_ok=True)
    if not path.exists() and not sliced.exists():
        with urllib.request.urlopen(urllib.request.Request(url, method="HEAD")) as r:
            size = int(r.headers["Content-Length"])
        if size <= SLICE_BYTES * SAMPLES * 2:
            urllib.request.urlretrieve(url, path)
        else:
            parts = []
            for i in range(SAMPLES):
                at = int(size * (0.03 + 0.95 * i / (SAMPLES - 1))) - SLICE_BYTES // 2
                at = max(0, min(at, size - SLICE_BYTES))
                req = urllib.request.Request(url, headers={"Range": f"bytes={at}-{at + SLICE_BYTES - 1}"})
                with urllib.request.urlopen(req) as r:
                    parts.append(r.read().decode("utf-8", "ignore"))
            sliced.write_text(SLICE_SEP.join(parts), encoding="utf-8")
    if sliced.exists():  # each slice starts and ends mid-line: drop those partial lines
        slices = [s.split("\n", 1)[-1].rsplit("\n", 1)[0] for s in sliced.read_text(encoding="utf-8").split(SLICE_SEP)]
        return "\n".join(" ".join(_clean_openiti(s)[:SAMPLE_WORDS]) for s in slices)
    words = _clean_openiti(path.read_text(encoding="utf-8"))
    if len(words) <= SAMPLES * SAMPLE_WORDS:
        return " ".join(words)
    body = words[len(words) * 3 // 100: len(words) * 98 // 100]  # skip editors' introductions and indexes
    starts = [round(i * (len(body) - SAMPLE_WORDS) / (SAMPLES - 1)) for i in range(SAMPLES)]
    return "\n".join(" ".join(body[s:s + SAMPLE_WORDS]) for s in starts)


def _classical() -> list[dict]:
    spec, versions = json.loads(CLASSICAL.read_text(encoding="utf-8")), _openiti_versions()
    return [{"id": f"classical:{b['book']}", "text": _openiti_text(b["book"], versions), "label": float(b["level"]),
             "group": b["science"], "title": b["title"]} for b in spec["ladders"]]


def _classical_pairs() -> list[dict]:
    spec, versions = json.loads(CLASSICAL.read_text(encoding="utf-8")), _openiti_versions()
    books = {b for p in spec["pairs"] for b in (p["base"], p["derived"])}
    return [{"id": f"classical:{b}", "text": _openiti_text(b, versions)} for b in sorted(books)]


SETS = {"emarati": _emarati, "dares": _dares, "gloss": _gloss, "araeye": _araeye, "hindawi": _hindawi,
        "classical": _classical}


def _measure(item: dict):
    import torch
    torch.set_num_threads(2)
    try:
        raw = score.raw_measures(pipeline.sentences([("", item["text"])], "ar"))
        return item["id"], {k: v for k, v in raw.items() if k != "coverage"}
    except ValueError:
        return item["id"], None


def measure(items: list[dict], workers: int) -> dict:
    import torch
    if workers > 2 and torch.cuda.is_available():
        workers = 2
    path = DIR / f"measures-ar-v{score.VERSION['ar']}.json"
    done = json.loads(path.read_text()) if path.exists() else {}
    todo = [it for it in items if it["id"] not in done]
    if todo:
        print(f"measuring {len(todo)} texts with {workers} workers ...")
        pool = mp.get_context("spawn").Pool(workers) if workers > 1 else None
        try:
            results = pool.imap_unordered(_measure, todo) if pool else map(_measure, todo)
            for i, (key, raw) in enumerate(results, 1):
                done[key] = raw
                if i % 10 == 0 or i == len(todo):
                    print(f"  {i}/{len(todo)}")
                    path.write_text(json.dumps(done, ensure_ascii=False))
        finally:
            if pool:
                pool.close()
                pool.join()
    return done


def book_score(raw: dict, cfg: dict, length: bool = True, neural: bool = True) -> float:
    """The book score from raw measures under one calibration (handles v5-v8 calibrations).
    length=False leaves length out (sampled texts); neural=False leaves the BAREC readability model out."""
    anchors = cfg["anchors"]
    if "samer_hard" in anchors:
        mapping = score.dimension_measures("ar")
    elif "samer" in anchors:
        mapping = {**score.DIMENSIONS, "vocabulary": ["samer"]}
    else:
        mapping = score.DIMENSIONS
    dims = score.dimensions_from_anchors(raw, "ar", anchors, mapping)
    if not neural:
        dims.pop("readability", None)
    weights = {"length": score.LENGTH_WEIGHT, **cfg["weights"]}  # a fitted length weight wins over the default
    if not length:
        weights["length"] = 0
    used = {k: w for k, w in weights.items() if k in dims and w > 0}
    return sum(dims[k] * w for k, w in used.items()) / sum(used.values())


TRUTH = {  # what each set's label is, and how its levels are grouped in the truth-vs-prediction table
    "emarati": ("school grade", lambda x: f"grade {x:g}"),
    "dares": ("school grade", lambda x: f"grade {x:g}"),
    "gloss": ("CEFR level for adult learners", lambda x: CEFR[int(x) - 1]),
    "araeye": ("readers' rating, 1 easy - 3 difficult (book mean, rounded)", lambda x: f"{round(x):g}"),
    "hindawi": ("BAREC level of the book (1-19, rounded)", lambda x: f"level {round(x):g}"),
    "classical": ("step on the study ladder of its science (1 = first book a student reads)", lambda x: f"step {x:g}"),
}


def pair_accuracy(pred: list[float], truth: list[float], groups: list | None = None) -> float:
    """Of all pairs of texts with different truth labels, the share the prediction puts in the same order.
    50% is a coin toss, 100% a perfect ranking; ties in the prediction count as half right. With groups,
    only texts in the same group are compared (a nahw book's step says nothing about a fiqh book's)."""
    right = total = 0.0
    for i in range(len(truth)):
        for j in range(i + 1, len(truth)):
            if truth[i] == truth[j] or (groups and groups[i] != groups[j]):
                continue
            total += 1
            agree = (pred[i] - pred[j]) * (truth[i] - truth[j])
            right += 1 if agree > 0 else 0.5 if agree == 0 else 0
    return right / total


def _rho(pred: list[float], truth: list[float], groups: list | None) -> float:
    """Spearman's rho; with groups, the mean over groups that have at least three different labels."""
    from scipy.stats import spearmanr
    if not groups:
        return float(spearmanr(pred, truth).statistic)
    rhos = []
    for g in set(groups):
        idx = [i for i, x in enumerate(groups) if x == g]
        if len({truth[i] for i in idx}) >= 3:
            rhos.append(float(spearmanr([pred[i] for i in idx], [truth[i] for i in idx]).statistic))
    return statistics.fmean(rhos) if rhos else float("nan")  # pairs have only two levels


def main() -> None:
    import csv

    import torch
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--compare", type=Path, help="an older weights.json to score the same texts with")
    p.add_argument("--sets", nargs="+", choices=list(SETS), default=list(SETS))
    p.add_argument("--workers", type=int, default=2 if torch.cuda.is_available() else 6)
    args = p.parse_args()
    items = {name: SETS[name]() for name in args.sets}
    pair_texts = _classical_pairs() if "classical" in items else []
    raws = measure([it for its in items.values() for it in its] + pair_texts, args.workers)
    configs = {"now": score.config("ar")}
    if args.compare:
        configs = {"before": json.loads(args.compare.read_text(encoding="utf-8"))["ar"], **configs}
    # baseline: sentence length alone, the core of the classic readability formulas
    models = {"sentence length only": lambda raw: raw["sentence_len"],
              **{f"model {c}": (lambda raw, cfg=cfg: book_score(raw, cfg)) for c, cfg in configs.items()},
              "model now (no neural)": lambda raw: book_score(raw, configs["now"], neural=False),
              "model now, without length": lambda raw: book_score(raw, configs["now"], length=False)}
    names = list(models)
    summary = ["# Arabic benchmark: truth vs model", "",
               "Truth is each text's human label. The model is the book score. **Pairs in order**: of every two texts "
               "with different truth labels, the share the model ranks the same way (50% = coin toss, 100% = perfect). "
               "**rho**: Spearman rank correlation with the truth (1 = same order, 0 = unrelated).", "",
               "| Set | Texts | " + " | ".join(f"{m}: pairs in order / rho" for m in names) + " |",
               "|---|---|" + "---|" * len(names)]
    details, rows = [], []
    for name, its in items.items():
        scored = [it for it in its if raws.get(it["id"])]
        truth = [it["label"] for it in scored]
        groups = [it["group"] for it in scored] if "group" in scored[0] else None
        preds = {m: [f(raws[it["id"]]) for it in scored] for m, f in models.items()}
        summary.append(f"| {name} | {len(scored)} | " + " | ".join(
            f"{pair_accuracy(preds[m], truth, groups):.0%} / {_rho(preds[m], truth, groups):+.2f}" for m in names) + " |")
        label, group = TRUTH[name]
        model_names = [m for m in names if m.startswith("model")]
        details += [f"## {name}: truth = {label}", "",
                    "| Truth | Texts | " + " | ".join(f"mean score, {m}" for m in model_names) + " |",
                    "|---|---|" + "---|" * len(model_names)]
        by_truth = {}
        for i, it in enumerate(scored):
            by_truth.setdefault(group(it["label"]), []).append(i)
        for g, idx in sorted(by_truth.items(), key=lambda kv: statistics.fmean(truth[i] for i in kv[1])):
            details.append(f"| {g} | {len(idx)} | " + " | ".join(
                f"{statistics.fmean(preds[m][i] for i in idx):.1f}" for m in model_names) + " |")
        details.append("")
        if name == "araeye":
            details += ["By variety (AraEyebility mixes MSA and Classical books):", "",
                        "| Variety | Texts | mean truth | " + " | ".join(f"{m}: mean / pairs / rho" for m in model_names) + " |",
                        "|---|---|---|" + "---|" * len(model_names)]
            for var in sorted({it["variety"] for it in scored}):
                idx = [i for i, it in enumerate(scored) if it["variety"] == var]
                vt = [truth[i] for i in idx]
                cells = [f"{statistics.fmean(preds[m][i] for i in idx):.1f} / "
                         f"{pair_accuracy([preds[m][i] for i in idx], vt):.0%} / "
                         f"{_rho([preds[m][i] for i in idx], vt, None):+.2f}" for m in model_names]
                details.append(f"| {var} | {len(idx)} | {statistics.fmean(vt):.2f} | " + " | ".join(cells) + " |")
            details.append("")
        if groups:  # each science's ladder, book by book
            non_inv = {"mustalah", "fiqh hanbali", "balagha", "tafsir"}
            ni_idx = [i for i, g in enumerate(groups) if g not in non_inv]
            ni_truth = [truth[i] for i in ni_idx]
            ni_groups = [groups[i] for i in ni_idx]
            ni_parts = [f"{m}: {pair_accuracy([preds[m][i] for i in ni_idx], ni_truth, ni_groups):.0%} / "
                        f"{_rho([preds[m][i] for i in ni_idx], ni_truth, ni_groups):+.2f}" for m in model_names]
            details += [f"Non-inverted ladders (excluding mustalah, fiqh hanbali, balagha, tafsir; n={len(ni_idx)}): "
                        + ", ".join(ni_parts) + ".", "",
                        "Each science's ladder, book by book (scores should climb down each list):", "",
                        "| Science | Step | Book | " + " | ".join(model_names) + " |",
                        "|---|---|---|" + "---|" * len(model_names)]
            for i in sorted(range(len(scored)), key=lambda i: (groups[i], truth[i])):
                details.append(f"| {groups[i]} | {truth[i]:g} | {scored[i]['title'][:40]} | "
                               + " | ".join(f"{preds[m][i]:.1f}" for m in model_names) + " |")
            details.append("")
        for i, it in enumerate(scored):
            rows.append({"set": name, "id": it["id"], "title": it.get("title", ""), "truth": it["label"],
                         **{m: round(preds[m][i], 2) for m in names}})
    if pair_texts:
        details += _pairs_report(raws, {m: f for m, f in models.items() if m.startswith("model")})
    report = "\n".join(summary + ["", "If the model is right, the mean score climbs as the truth level rises.", ""] + details)
    print("\n" + report)
    (DIR / "report.md").write_text(report, encoding="utf-8")
    with open(DIR / "texts.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    print(f"\nwrote {DIR / 'report.md'} and every text's truth and scores to {DIR / 'texts.csv'}")


def _pairs_report(raws: dict, models: dict) -> list[str]:
    """Matn vs sharh (and sharh vs hashiya, original vs mukhtasar): which side the model scores harder.
    There is no truth here, only the research's prediction that the explaining text reads easier."""
    spec = json.loads(CLASSICAL.read_text(encoding="utf-8"))
    pairs = [p for p in spec["pairs"] if raws.get(f"classical:{p['base']}") and raws.get(f"classical:{p['derived']}")]
    lines = ["## Same content, two texts: which reads harder?", "",
             "No truth here: a sharh comes later in study, but it is written to explain its matn, so research expects "
             "it to *read* easier. A mukhtasar is shorter but can be denser. Share = pairs where the derived text "
             "scores lower (easier) than its base.", "",
             "| Kind | Pairs | " + " | ".join(f"derived easier, {m}" for m in models) + " |", "|---|---|" + "---|" * len(models)]
    for kind in sorted({p["kind"] for p in pairs}):
        ps = [p for p in pairs if p["kind"] == kind]
        lines.append(f"| {kind} | {len(ps)} | " + " | ".join(
            f"{sum(f(raws['classical:' + p['derived']]) < f(raws['classical:' + p['base']]) for p in ps)}/{len(ps)}"
            for f in models.values()) + " |")
    now = models["model now"]
    lines += ["", "| Kind | Base text | Score | Derived text | Score |", "|---|---|---|---|---|"]
    for p in pairs:
        lines.append(f"| {p['kind']} | {p['base'].split('.')[1]} | {now(raws['classical:' + p['base']]):.1f} | "
                     f"{p['derived'].split('.')[1]} | {now(raws['classical:' + p['derived']]):.1f} |")
    return lines + [""]


if __name__ == "__main__":
    main()
