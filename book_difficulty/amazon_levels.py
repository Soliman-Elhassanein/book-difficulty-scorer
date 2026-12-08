"""Keep the Amazon Reviews 2023 book records that carry a Lexile measure, a grade level or a reading age.

  uv run python -m book_difficulty.amazon_levels

Input: meta_Books.jsonl from Amazon Reviews 2023 (Hou et al. 2024, McAuley Lab; 14.7 GB, research use), saved as
data/catalogs/amazon/meta_Books.jsonl. Download it once from
  https://huggingface.co/datasets/McAuley-Lab/Amazon-Reviews-2023/resolve/main/raw/meta_categories/meta_Books.jsonl
Output: data/catalogs/amazon/lexile_books.jsonl, one compact record per book (title, author, ISBNs, Lexile, grade
level, reading age, publisher, pages, rating), read by lexile_benchmark.py. About 118k books carry a Lexile,
305k a grade level and 275k a reading age; Amazon shows no ATOS.
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent / "data" / "catalogs" / "amazon"
URL = ("https://huggingface.co/datasets/McAuley-Lab/Amazon-Reviews-2023/resolve/main/raw/meta_categories/"
       "meta_Books.jsonl")
src, out = HERE / "meta_Books.jsonl", HERE / "lexile_books.jsonl"
if not src.exists():
    sys.exit(f"missing {src}; download it from {URL}")
n = kept = lexile = 0
with open(src, encoding="utf-8", errors="ignore") as f, open(out, "w", encoding="utf-8") as w:
    for line in f:
        n += 1
        if "Lexile" not in line and "Grade level" not in line:
            continue
        try:
            r = json.loads(line)
        except json.JSONDecodeError:
            continue
        d = r.get("details") or {}
        if isinstance(d, str):
            try:
                d = json.loads(d)
            except json.JSONDecodeError:
                d = {}
        lx, grade = d.get("Lexile measure"), d.get("Grade level")
        if not lx and not grade:
            continue
        author = r.get("author") or {}
        rec = {
            "asin": r.get("parent_asin"), "title": r.get("title"), "subtitle": r.get("subtitle"),
            "author": author.get("name") if isinstance(author, dict) else author,
            "isbn13": d.get("ISBN 13"), "isbn10": d.get("ISBN 10"), "lexile": lx, "grade_level": grade,
            "reading_age": d.get("Reading age"), "publisher": d.get("Publisher"), "language": d.get("Language"),
            "pages": d.get("Paperback") or d.get("Hardcover") or d.get("Print length"),
            "rating": r.get("average_rating"), "rating_count": r.get("rating_number"),
            "categories": r.get("categories"),
        }
        w.write(json.dumps(rec, ensure_ascii=False) + "\n")
        kept += 1
        lexile += bool(lx)
        if n % 500_000 == 0:
            print(f"{n:,} read, {kept:,} kept, {lexile:,} with Lexile", file=sys.stderr, flush=True)
print(f"done: {n:,} books read, {kept:,} kept, {lexile:,} with a Lexile -> {out}")
