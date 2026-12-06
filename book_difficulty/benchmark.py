"""Arabic benchmark: does the book score rank texts in the same order as people and school grades do?

  uv run python -m book_difficulty.benchmark                                   # score with weights.json
  uv run python -m book_difficulty.benchmark --compare data/benchmark/weights-before.json

Five sets, each with its own difficulty label; the result is Spearman's rho between our score and it:

  emarati   35 UAE school textbooks, grades 1-12 (their BAREC documents joined per book)
  dares     Saudi school passages (DARES 2.0), grades 1-12, joined per subject and grade
  gloss     MSA reading passages for adult learners (DLIFLC GLOSS via Khallaf & Sharoff), CEFR A1.1-B2
  araeye    92 book excerpts, MSA and Classical (AraEyebility), rated Easy / Medium / Difficult
  hindawi   whole Hindawi books (first 12,000 words), labelled with BAREC's mean level for that book

Only emarati and hindawi share texts with the BAREC calibration data, and their labels (grade, a whole
book's level) are not what the weights were fitted to. Sources download to data/benchmark/src/ on first
run; texts are measured once and cached in data/benchmark/, so scoring with new weights is instant.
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
DIR = ROOT / "data" / "benchmark"
SRC = DIR / "src"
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


SETS = {"emarati": _emarati, "dares": _dares, "gloss": _gloss, "araeye": _araeye, "hindawi": _hindawi}


def _measure(item: dict):
    import torch
    torch.set_num_threads(2)
    try:
        raw = score.raw_measures(pipeline.sentences([("", item["text"])], "ar"))
        return item["id"], {k: v for k, v in raw.items() if k != "coverage"}
    except ValueError:
        return item["id"], None


def measure(items: list[dict], workers: int) -> dict:
    path = DIR / f"measures-ar-v{score.VERSION['ar']}.json"
    done = json.loads(path.read_text()) if path.exists() else {}
    todo = [it for it in items if it["id"] not in done]
    if todo:
        print(f"measuring {len(todo)} texts with {workers} workers ...")
        with mp.get_context("spawn").Pool(workers) as pool:
            for i, (key, raw) in enumerate(pool.imap_unordered(_measure, todo), 1):
                done[key] = raw
                if i % 10 == 0 or i == len(todo):
                    print(f"  {i}/{len(todo)}")
                    path.write_text(json.dumps(done, ensure_ascii=False))
    return done


def book_score(raw: dict, cfg: dict) -> float:
    """The book score from raw measures under one calibration. A calibration without a SAMER anchor (from
    before Arabic v6) scores vocabulary on n95, as it did then."""
    anchors = cfg["anchors"]
    mapping = {**score.DIMENSIONS, "vocabulary": ["samer"] if "samer" in anchors else ["n95"]}
    dims = {}
    for dim, measures in mapping.items():
        parts = [score.scale(raw[m], m, anchors) for m in measures if raw.get(m) is not None and m in anchors]
        if parts:
            dims[dim] = statistics.fmean(parts)
    weights = {**cfg["weights"], "length": score.LENGTH_WEIGHT}
    used = {k: w for k, w in weights.items() if k in dims and w > 0}
    return sum(dims[k] * w for k, w in used.items()) / sum(used.values())


def main() -> None:
    from scipy.stats import spearmanr
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--compare", type=Path, help="an older weights.json to score the same texts with")
    p.add_argument("--sets", nargs="+", choices=list(SETS), default=list(SETS))
    p.add_argument("--workers", type=int, default=6)
    args = p.parse_args()
    items = {name: SETS[name]() for name in args.sets}
    raws = measure([it for its in items.values() for it in its], args.workers)
    configs = {"now": score.config("ar")}
    if args.compare:
        configs = {"before": json.loads(args.compare.read_text(encoding="utf-8"))["ar"], **configs}
    results = {}
    print(f"\n| Set | Texts | {' | '.join(f'rho {c}' for c in configs)} |\n|---|---|{'---|' * len(configs)}")
    for name, its in items.items():
        scored = [it for it in its if raws.get(it["id"])]
        labels = [it["label"] for it in scored]
        rhos = {c: float(spearmanr([book_score(raws[it["id"]], cfg) for it in scored], labels).statistic)
                for c, cfg in configs.items()}
        results[name] = {"n": len(scored), **rhos}
        print(f"| {name} | {len(scored)} | {' | '.join(f'{r:+.3f}' for r in rhos.values())} |")
    (DIR / "results.json").write_text(json.dumps(results, indent=1))


if __name__ == "__main__":
    main()
