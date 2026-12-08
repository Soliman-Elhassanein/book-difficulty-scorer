"""Lexile and ATOS levels from the Libby (OverDrive) catalogue dump, for the external benchmark.

  uv run python -m book_difficulty.libby

Reads data/libby/annas_archive_meta__aacid__libby_records__*.jsonl.seekable.zst (Anna's Archive `libby_records`,
a Sept 2024 snapshot of Libby's own title records, ~6 GB) and keeps only the records that carry a level:
one row per OverDrive title id, written to data/libby/libby_levels.csv (gitignored, like all level data).
"""
import csv
import subprocess
from collections import Counter
from pathlib import Path

import orjson

ROOT = Path(__file__).resolve().parent.parent
DIR = ROOT / "data" / "libby"
OUT = DIR / "libby_levels.csv"
FIELDS = ["overdrive_id", "title", "subtitle", "author", "publisher", "imprint", "type", "language", "isbn",
          "public_domain", "lexile", "atos", "interest_level", "reading_level"]


def _row(m: dict) -> dict | None:
    levels = {x.get("id"): x.get("value") for x in m.get("levels") or [] if isinstance(x, dict)}
    if not levels.get("lexile") and not levels.get("atos"):
        return None
    authors = [c.get("name") for c in m.get("creators") or [] if c.get("role") == "Author" and c.get("name")]
    isbns = {i.get("value") for f in m.get("formats") or [] for i in f.get("identifiers") or []
             if i.get("type") == "ISBN" and i.get("value")}
    return {
        "overdrive_id": m.get("id"), "title": m.get("title") or "", "subtitle": m.get("subtitle") or "",
        "author": "; ".join(authors) or m.get("firstCreatorName") or "",
        "publisher": (m.get("publisher") or {}).get("name") or "", "imprint": (m.get("imprint") or {}).get("name") or "",
        "type": (m.get("type") or {}).get("id") or "",
        "language": ",".join(lang.get("id") or "" for lang in m.get("languages") or []),
        "isbn": " ".join(sorted(isbns)), "public_domain": int(bool(m.get("isPublicDomain"))),
        "lexile": levels.get("lexile") or "", "atos": levels.get("atos") or "",
        "interest_level": levels.get("interest-level") or "", "reading_level": levels.get("reading-level") or "",
    }


def extract() -> Counter:
    src = sorted(DIR.glob("annas_archive_meta__aacid__libby_records__*.zst"))
    if not src:
        raise SystemExit(f"no libby_records dump in {DIR}")
    seen: set[str] = set()
    n = Counter()
    proc = subprocess.Popen(["zstd", "-dcq", str(src[-1])], stdout=subprocess.PIPE, bufsize=1 << 20)
    with open(OUT.with_suffix(".tmp"), "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=FIELDS)
        w.writeheader()
        for line in proc.stdout:
            n["records"] += 1
            if n["records"] % 1_000_000 == 0:
                print(f"  {n['records']:,} records read, {n['kept']:,} kept", flush=True)
            if b'"levels":[{' not in line:  # cheap pre-filter: most records have no level
                continue
            row = _row(orjson.loads(line)["metadata"])
            if row is None or row["overdrive_id"] in seen:
                continue
            seen.add(row["overdrive_id"])
            w.writerow(row)
            n["kept"] += 1
            n["lexile"] += bool(row["lexile"])
            n["atos"] += bool(row["atos"])
            n["both"] += bool(row["lexile"] and row["atos"])
            n["english"] += row["language"].startswith("en")
    if proc.wait() != 0:
        raise SystemExit(f"zstd failed with exit code {proc.returncode}")
    OUT.with_suffix(".tmp").replace(OUT)
    return n


def main() -> None:
    n = extract()
    print(f"{n['records']:,} records; {n['kept']:,} distinct titles with a level → {OUT.relative_to(ROOT)}")
    print(f"  Lexile {n['lexile']:,} · ATOS {n['atos']:,} · both {n['both']:,} · English {n['english']:,}")


if __name__ == "__main__":
    main()
