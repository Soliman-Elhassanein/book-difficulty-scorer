"""Score the Project Gutenberg books that have a published Lexile, ATOS or grade level (source "gutenberg").

  uv run python -m book_difficulty.gutenberg select   pick the books, save their texts to data/gutenberg/selected.parquet
  uv run python -m book_difficulty.gutenberg run      score them into results/library.db (resumable, parallel)

The collection is the sedthh/gutenberg_english dataset, saved as data/gutenberg/train-*.parquet (~48k books).
Scoring all of it would take hours and most books have no published level to compare with, so `select` keeps only
English books whose title and author match a Lexile/ATOS row (lexile_benchmark.records) or an Amazon grade level,
and that aren't already scored from data/books or Standard Ebooks. Of several Gutenberg editions, the longest wins.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import unicodedata
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:  # workers run this file as a script
    sys.path.insert(0, str(ROOT))

GB_DIR = ROOT / "data" / "gutenberg"
SELECTED = GB_DIR / "selected.parquet"
OUT_DIR = ROOT / "results" / "gutenberg"
SOURCE = "gutenberg"
FAILURES_FILE = OUT_DIR / "failures.json"
SHARDS_DIR = OUT_DIR / "shards"
ONE_BLANK = re.compile(r"(?<=\S)[ \t]*\n[ \t]*\n(?=[ \t]*\S)")  # exactly one blank line between two text lines


def _undouble(text: str) -> str:
    """Some texts in this dataset have a blank line after every wrapped line, which the scorer would read as a
    paragraph break per line. When no two text lines touch and the lines are wrapped short, drop the single blank
    lines; real paragraph breaks are two or more blank lines there and stay."""
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    lines = text.split("\n")
    nonblank = [i for i, ln in enumerate(lines[:-1]) if ln.strip()]
    if len(nonblank) < 50:
        return text
    touching = sum(1 for i in nonblank if lines[i + 1].strip()) / len(nonblank)
    lengths = sorted(len(lines[i].strip()) for i in nonblank)
    if touching < 0.05 and lengths[len(lengths) // 2] < 100:
        text = ONE_BLANK.sub("\n", text)
    return text


def chapters(text: str) -> list[tuple[str, str]]:
    from book_difficulty import extract
    parts = extract._split_headings(extract._clean_txt(_undouble(text)))
    return extract._merge_small([(t, unicodedata.normalize("NFKC", x)) for t, x in parts])


def _references() -> dict[str, list[dict]]:
    """main title -> rows with a published level (Lexile/ATOS from every source, Amazon grade level)."""
    from book_difficulty import catalogs
    from book_difficulty import lexile_benchmark as lb
    idx = defaultdict(list)
    for r in lb.records():
        idx[catalogs._main_title(r["title"])].append(r)
    return idx


def cmd_select(_args) -> None:
    import pyarrow as pa
    import pyarrow.parquet as pq

    from book_difficulty import catalogs, cli, store
    refs = _references()
    have = defaultdict(list)  # main title -> surnames of English books already scored elsewhere
    for src in ("local", "standard-ebooks"):
        for b in store.load(cli.LIBRARY, src).values():
            if b["lang"] == "en":
                for title, author in catalogs.title_authors(b):
                    have[catalogs._main_title(title)].append(catalogs._surnames(author))

    best: dict[tuple, dict] = {}
    counts = defaultdict(int)
    for p in sorted(GB_DIR.glob("train-*.parquet")):
        f = pq.ParquetFile(p)
        for g in range(f.num_row_groups):
            metas = [json.loads(m) for m in f.read_row_group(g, columns=["METADATA"]).column(0).to_pylist()]
            wanted = {}
            for i, m in enumerate(metas):
                if m.get("language") != "en":
                    continue
                counts["english"] += 1
                key, names = catalogs._main_title(m["title"]), catalogs._surnames(m["authors"])
                if not names or not any(catalogs._same_author(names, catalogs._surnames(r["author"]))
                                        for r in refs.get(key, [])):
                    continue
                if any(catalogs._same_author(names, h) for h in have.get(key, [])):
                    counts["already scored"] += 1
                    continue
                wanted[i] = (key, " ".join(sorted(names)))
            if not wanted:
                continue
            texts = f.read_row_group(g, columns=["TEXT"]).column(0)
            for i, k in wanted.items():
                text = texts[i].as_py() or ""
                if k not in best or len(text) > len(best[k]["text"]):
                    m = metas[i]
                    best[k] = {"id": int(m["text_id"]), "title": " ".join(m["title"].split()), "author": m["authors"],
                               "subjects": m.get("subjects") or "", "bookshelves": m.get("bookshelves") or "",
                               "text": text}
            del texts
    rows = sorted(best.values(), key=lambda r: r["id"])
    pq.write_table(pa.Table.from_pylist(rows), SELECTED)
    print(f"{counts['english']:,} English Gutenberg books; {counts['already scored']} match a book already scored; "
          f"{len(rows)} selected (one edition each) -> {SELECTED}")


def load_rows() -> list[dict]:
    import pyarrow.parquet as pq
    rows = pq.read_table(SELECTED).to_pylist()
    for r in rows:
        r["link"] = f"https://www.gutenberg.org/ebooks/{r['id']}"
    return rows


def score_row(row: dict, cal_id: str) -> dict:
    from book_difficulty import levels, pipeline, standard_ebooks
    parts = chapters(row["text"])
    if not parts:
        raise ValueError("no chapters left after cleaning")
    genres = "; ".join(x for x in (row["bookshelves"], row["subjects"]) if x)
    result = pipeline.score_chapters(parts, "en")
    return {
        "path": row["link"], "name": f"{row['title']} - {row['author']}", "title": row["title"],
        "author": row["author"], "link": row["link"], "gutenberg_id": row["id"],
        "gutenberg_subjects": row["subjects"], "genres": genres,
        "form": standard_ebooks.classify_form(row["title"], row["text"], [t for t, _ in parts]),
        "lang": "en", "stamp": standard_ebooks._version(), "calibration": cal_id,
        **result, **levels.estimate(result["raw"]),
    }


def main() -> None:
    from book_difficulty import standard_ebooks as se
    me = sys.modules[__name__]
    p = argparse.ArgumentParser()
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("select").set_defaults(func=cmd_select)
    r = sub.add_parser("run")
    r.add_argument("--workers", type=int, default=10)
    r.set_defaults(func=lambda a: se.cmd_run(a, me))
    w = sub.add_parser("_worker")
    w.add_argument("worker_id", type=int)
    w.add_argument("workers", type=int)
    w.set_defaults(func=lambda a: se.cmd_worker(a, me))
    args = p.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
