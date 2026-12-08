"""External benchmark: our book scores against Lexile and ATOS levels published by others.

  uv run python -m book_difficulty.lexile_benchmark

Sources (gitignored, collected by hand or by the search workers; see results/lexile-search/):
  data/catalogs/amazon/lexile_books.jsonl        Amazon Reviews 2023 book metadata (McAuley Lab), Lexile field
  data/lexile-sources/claude/openlibrary_lexile_editions.csv, overdrive_sample_lapl.csv
  data/libby/libby_levels.csv                    Libby/OverDrive catalogue levels (book_difficulty.libby)
  data/lexile-sources/{codex,glm}/*.csv          publisher, school and library lists (title,author,isbn,lexile,atos,...)
Amazon's publisher grade range ("3 - 7", "Kindergarten and up") is a third, coarser reference: its lower end.

A Lexile or ATOS value belongs to one edition, and adapted, abridged or graphic-novel editions score far lower
than the original. So values flagged GN (graphic novel), HL (hi-lo), NP (non-prose) or from an adaptation-looking
title, series or publisher are dropped, and a book's value is the median of the top cluster of what is left.
Writes results/benchmark/lexile/{matches.csv,report.md}; the values themselves stay out of git.
"""
import csv
import json
import re
import statistics
from collections import defaultdict
from pathlib import Path

from scipy.stats import pearsonr, spearmanr

from . import catalogs, cli, score, store

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "data" / "lexile-sources"
OUT = ROOT / "results" / "benchmark" / "lexile"
ADAPTED = re.compile(
    r"adapt|retold|re-told|retelling|abridg|graphic|manga|classic starts|calico|stepping stone|young readers?"
    r"|for kids|for children|for young|told to|easy reader|\breaders?\b|illustrated classics|great illustrated"
    r"|bring the classics|campfire|baker street|level \d|stage \d|bookworms|penguin readers|oxford reading"
    r"|dover children|junior classics|kids classics|picture book|board book|coloring|study guide|sparknotes"
    r"|cliffs ?notes|summary|workbook|companion|teacher'?s|lesson plan|unit study|novel units|literature guide",
    re.I)
LEXILE = re.compile(r"(?i)^\s*(AD|NC|HL|IG|GN|BR|NP)?\s*(\d{1,4})?\s*L?\s*$")
DROP_CODES = {"GN", "HL", "NP"}


def _lexile(raw) -> int | None:
    """'1070L' -> 1070, 'AD540L' -> 540, 'BR80L' -> -80 (beginning reader); None if unusable."""
    if raw is None:
        return None
    s = str(raw).strip().replace(",", "")
    if not s or s.upper() in ("NP", "N/A", "NA", "-"):
        return None
    m = LEXILE.match(s)
    if not m or not m.group(2):
        return None
    code, value = (m.group(1) or "").upper(), int(m.group(2))
    if code in DROP_CODES:
        return None
    return -value if code == "BR" else value


def _atos(raw) -> float | None:
    try:
        v = float(str(raw).strip())
    except (TypeError, ValueError):
        return None
    return v if 0 < v <= 13 else None


def _grade(raw) -> int | None:
    """Lower end of a publisher grade range: '3 - 7' -> 3, 'Kindergarten and up' -> 0, 'Preschool - 2' -> -1."""
    m = re.match(r"\s*(\d+|Preschool|P\b|Kindergarten)", str(raw or ""))
    if not m:
        return None
    return {"Kindergarten": 0}.get(m.group(1), -1) if not m.group(1).isdigit() else int(m.group(1))


def records() -> list[dict]:
    """Every (title, author, lexile, atos, grade, source) row from all sources, adaptations dropped."""
    out = []

    def add(title, author, lexile, atos, source, extra="", grade=None):
        if not title or ADAPTED.search(f"{title} {extra}"):
            return
        lx, at, gr = _lexile(lexile), _atos(atos), _grade(grade)
        if lx is not None or at is not None or gr is not None:
            out.append({"title": title, "author": author or "", "lexile": lx, "atos": at, "grade": gr,
                        "source": source})

    amazon = ROOT / "data" / "catalogs" / "amazon" / "lexile_books.jsonl"
    if amazon.exists():
        with open(amazon, encoding="utf-8") as fh:
            for line in fh:
                r = json.loads(line)
                add(r["title"], r["author"], r["lexile"], None, "amazon",
                    f"{r.get('subtitle') or ''} {r.get('publisher') or ''} {' '.join(r.get('categories') or [])}",
                    r.get("grade_level"))
    ol = SRC / "claude" / "openlibrary_lexile_editions.csv"
    if ol.exists():
        with open(ol, encoding="utf-8") as fh:
            for r in csv.DictReader(fh):
                add(r["title"], r["work_authors"], r["lexile_raw"], None, "openlibrary",
                    f"{r.get('subtitle', '')} {r.get('publishers', '')}")
    od = SRC / "claude" / "overdrive_sample_lapl.csv"
    if od.exists():
        with open(od, encoding="utf-8") as fh:
            for r in csv.DictReader(fh):
                add(r["title"], r["author"], r["lexile"], r["atos"], "overdrive", r.get("publisher", ""))
    libby = ROOT / "data" / "libby" / "libby_levels.csv"  # written by book_difficulty.libby
    if libby.exists():
        seen = set()  # Libby lists one record many times over (reprints, audiobooks): one vote per distinct level
        with open(libby, encoding="utf-8") as fh:
            for r in csv.DictReader(fh):
                key = (catalogs._main_title(r["title"]), r["author"].lower(), r["lexile"], r["atos"])
                if not r["language"].startswith("en") or r["type"] not in ("ebook", "audiobook") or key in seen:
                    continue
                seen.add(key)
                add(r["title"], r["author"], "" if r["lexile"] == "0" else r["lexile"],  # 0 = not measured
                    r["atos"], "overdrive/libby", f"{r['subtitle']} {r['publisher']} {r['imprint']}")
    for folder in ("codex", "glm"):
        for f in sorted((SRC / folder).glob("*.csv")):
            with open(f, encoding="utf-8", errors="ignore") as fh:
                rows = csv.DictReader(fh)
                if not rows.fieldnames or rows.fieldnames[:5] != ["title", "author", "isbn", "lexile", "atos"]:
                    continue
                for r in rows:
                    add(r["title"], r["author"], r["lexile"], r["atos"], f"{folder}/{f.stem}", r.get("other_level", ""))
    return out


def _top_cluster(values: list[float], width: float) -> float:
    """Median of the values near the high end: adaptations only ever pull a book's value down."""
    hi = sorted(values)[int(0.8 * (len(values) - 1))]
    return statistics.median(v for v in values if abs(v - hi) <= width)


def match(recs: list[dict]) -> list[dict]:
    idx = defaultdict(list)
    for r in recs:
        idx[catalogs._main_title(r["title"])].append(r)
    rows = []
    for source in ("local", "standard-ebooks", "gutenberg"):
        for b in store.load(cli.LIBRARY, source).values():
            if b["lang"] != "en" or not (b.get("stamp") or "").startswith(f"v{score.VERSION['en']}"):
                continue
            if source == "local" and "/data/books/" not in b["path"]:
                continue  # your own reading folder stays out of the benchmark
            found = []
            for title, author in catalogs.title_authors(b):
                surnames = catalogs._surnames(author)
                found = [r for r in idx.get(catalogs._main_title(title), [])
                         if surnames and catalogs._same_author(surnames, catalogs._surnames(r["author"]))]
                if found:
                    break
            lex = [r["lexile"] for r in found if r["lexile"] is not None]
            atos = [r["atos"] for r in found if r["atos"] is not None]
            grade = [r["grade"] for r in found if r["grade"] is not None]
            if not lex and not atos and not grade:
                continue
            rows.append({
                "book": b["name"], "source": source, "score": round(b["score"], 1),
                "lexile": round(_top_cluster(lex, 150)) if lex else None, "lexile_n": len(lex),
                "lexile_sources": len({r["source"].split("/")[0] for r in found if r["lexile"] is not None}),
                "atos": round(_top_cluster(atos, 1.0), 1) if atos else None, "atos_n": len(atos),
                "grade": _top_cluster(grade, 2) if grade else None, "grade_n": len(grade),
                "words": b["raw"]["words"], "sentence_len": b["raw"].get("sentence_len"),
                "zipf_cont": b["raw"].get("zipf_cont"), **{f"dim_{k}": round(v, 1) for k, v in b["dims"].items()},
                "_raw": b["raw"], "_genres": (b.get("genres") or "").lower(),  # for levels.py, not written out
            })
    return rows


def _corr(rows, x, y) -> str:
    pairs = [(r[x], r[y]) for r in rows if r.get(x) is not None and r.get(y) is not None]
    if len(pairs) < 5:
        return "n/a"
    xs, ys = zip(*pairs)
    return f"ρ {spearmanr(xs, ys).statistic:+.2f} · r {pearsonr(xs, ys).statistic:+.2f} (n={len(pairs)})"


def _cv_error(rows, x, y, k: int = 10) -> str:
    """Error in y's own units after a straight-line conversion from x, fitted 10-fold (each book converted by a
    line fitted without it). Only those two numbers see the target; the score's weights never do."""
    import numpy as np
    pairs = [(r[x], r[y]) for r in rows if r.get(x) is not None and r.get(y) is not None]
    if len(pairs) < 3 * k:
        return "n/a"
    xs, ys = (np.array(v, float) for v in zip(*pairs))
    folds = np.random.default_rng(0).permutation(len(ys)) % k
    pred = np.empty_like(ys)
    for f in range(k):
        b, a = np.polyfit(xs[folds != f], ys[folds != f], 1)
        pred[folds == f] = a + b * xs[folds == f]
    e = pred - ys
    return f"MSE {np.mean(e**2):,.2f} · RMSE {np.sqrt(np.mean(e**2)):,.2f} · MAE {np.mean(np.abs(e)):,.2f} (n={len(ys)})"


def main() -> None:
    recs = records()
    rows = match(recs)
    OUT.mkdir(parents=True, exist_ok=True)
    keys = sorted({k for r in rows for k in r if not k.startswith("_")}, key=lambda k: (k.startswith("dim_"), k))
    with open(OUT / "matches.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=keys, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)
    sure = [r for r in rows if r["lexile_sources"] >= 2]
    lines = ["# External benchmark: book score vs published Lexile and ATOS", "",
             f"{len(recs):,} usable source rows (adaptations, graphic novels, hi-lo and non-prose dropped); "
             f"{len(rows)} of our scored English books matched ({sum(r['lexile'] is not None for r in rows)} with "
             f"Lexile, {sum(r['atos'] is not None for r in rows)} with ATOS, "
             f"{sum(r['grade'] is not None for r in rows)} with an Amazon grade range).", "",
             "| Comparison | Book score | Sentence length alone | Content-word rarity alone |", "|---|---|---|---|"]
    for label, subset, target in [("All books vs Lexile", rows, "lexile"),
                                  ("Lexile from 2+ independent sources", sure, "lexile"),
                                  ("Local classics vs Lexile", [r for r in rows if r["source"] == "local"], "lexile"),
                                  ("Standard Ebooks vs Lexile", [r for r in rows if r["source"] == "standard-ebooks"],
                                   "lexile"),
                                  ("Gutenberg vs Lexile", [r for r in rows if r["source"] == "gutenberg"], "lexile"),
                                  ("All books vs ATOS", rows, "atos"),
                                  ("All books vs Amazon grade (lower end)", rows, "grade")]:
        lines.append(f"| {label} | {_corr(subset, 'score', target)} | {_corr(subset, 'sentence_len', target)} "
                     f"| {_corr(subset, 'zipf_cont', target)} |")
    prose = [r for r in rows if not any(g in r["_genres"] for g in ("drama", "poetry", "plays", "verse"))]
    lines += ["", "**Error after converting the book score with a straight line** (prose books, 10-fold "
              "cross-validated; the score's weights never see Lexile or ATOS):", "",
              f"- Lexile: {_cv_error(prose, 'score', 'lexile')}", f"- ATOS: {_cv_error(prose, 'score', 'atos')}"]
    dims = sorted({k for r in rows for k in r if k.startswith("dim_")})
    lines += ["", "**Each component vs Lexile:** " + ", ".join(
        f"{d[4:]} {_corr(rows, d, 'lexile').split(' ·')[0]}" for d in dims), ""]
    lx = [r for r in rows if r["lexile"] is not None]
    if len(lx) >= 10:
        rank = {id(r): i for i, r in enumerate(sorted(lx, key=lambda r: r["score"]))}
        lrank = {id(r): i for i, r in enumerate(sorted(lx, key=lambda r: r["lexile"]))}
        gap = sorted(lx, key=lambda r: rank[id(r)] - lrank[id(r)])
        for title, part in (("We score harder than Lexile does", gap[::-1][:15]),
                            ("We score easier than Lexile does", gap[:15])):
            lines += [f"## {title}", "", "| Book | Our score | Lexile | Sources | ATOS |", "|---|---|---|---|---|"]
            lines += [f"| {r['book']} | {r['score']} | {r['lexile']}L | {r['lexile_sources']} ({r['lexile_n']} values) "
                      f"| {r['atos'] or '–'} |" for r in part]
            lines.append("")
    (OUT / "report.md").write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines[:16]))
    print(f"\nwrote {OUT / 'report.md'} and {OUT / 'matches.csv'}")


if __name__ == "__main__":
    main()
