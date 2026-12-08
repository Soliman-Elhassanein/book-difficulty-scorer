"""Score the Standard Ebooks catalogue into results/library.db (source "standard-ebooks").

Run: uv run python -m book_difficulty.standard_ebooks run|check-sample
The catalogue comes from the Nelathan/standardebooks dataset, saved as data/standard-ebooks/train-*.parquet.
"""
from __future__ import annotations

import argparse
import gc
import json
import os
import re
import selectors
import shutil
import subprocess
import sys
import time
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SE_DIR = ROOT / "data" / "standard-ebooks"     # the downloaded catalogue
OUT_DIR = ROOT / "results" / "standard-ebooks"  # failures and in-progress worker shards
LIBRARY_FILE = ROOT / "results" / "library.db"  # shared with the local books; these rows have source "standard-ebooks"
SOURCE = "standard-ebooks"
FAILURES_FILE = OUT_DIR / "failures.json"
SHARDS_DIR = OUT_DIR / "shards"

if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

HEADING_RE = re.compile(r"^(#{1,6})[ \t]+(.+?)\s*#*\s*$", re.MULTILINE)
EXTRA_DROP_RE = re.compile(
    r"^(?:list of illustrations|illustrations|endnotes|footnotes|colophon|imprint|"
    r"uncopyright|loi|transcriber.?s? notes?)\b",
    re.IGNORECASE,
)

PLAY_TITLE_RE = re.compile(r"\b(?:plays|comedies|tragedies|dramas)\b", re.IGNORECASE)
PLAY_HEADING_RE = re.compile(
    r"^\s*(?:act|scene)\s+(?:[ivxlcdm]+|\d+|one|two|three|four|five)\b", re.IGNORECASE
)
DRAMATIS_RE = re.compile(r"^\s*dramatis personae\b", re.IGNORECASE)
SMASHED_SPEAKER_RE = re.compile(r'[.!?\"][A-Z][a-z]+')

POETRY_TITLE_RE = re.compile(
    r"\b(?:poetry|poems|sonnets|odes|verse|ballads|elegies|idylls|epigrams|rhymes)\b",
    re.IGNORECASE,
)
SHORT_FICTION_RE = re.compile(
    r"\b(?:short fiction|short stories|stories|tales|fables|sketches|fairy tales)\b",
    re.IGNORECASE,
)
NONFICTION_RE = re.compile(
    r"\b(?:essays|letters|speeches|sermons|dialogues|treatise|principles of|origin of|"
    r"inquiry|critique of|history of|autobiography|memoirs|confessions|meditations|"
    r"discourses|aphorisms|maxims|manual|handbook|biography|life of)\b",
    re.IGNORECASE,
)


def se_web_url(link: str) -> str:
    slug = link.rstrip("/").rsplit("/", 1)[-1]
    return f"https://standardebooks.org/ebooks/{slug.replace('_', '/', 2)}"


def _clean_heading(raw: str) -> str:
    text = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", raw)
    text = text.replace("↩", "")
    text = re.sub(r"[*_`]+", "", text)
    return " ".join(text.split())[:80]


def _clean_body(body: str) -> str:
    text = unicodedata.normalize("NFKC", body).replace("\u2060", "").replace("\ufeff", "")
    text = re.sub(r"!\[[^\]]*\]\([^)]*\)", "", text)
    text = re.sub(r"\[\d+\]\([^)]*\)", "", text)
    text = text.replace("↩", "")
    text = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", text)
    text = re.sub(r"(?m)^[ \t]*(?:[-*_][ \t]*){3,}$", "", text)
    text = re.sub(r"(?m)^(?:[ \t]*>[ \t]?)+", "", text)
    text = re.sub(r"\*+", "", text)
    text = re.sub(r"(?<!\w)_+|_+(?!\w)", "", text)
    text = text.replace("`", "")
    paras = [" ".join(p.split()) for p in re.split(r"\n\s*\n", text)]
    return "\n\n".join(p for p in paras if p)


def extract_raw_headings(text: str) -> list[str]:
    return [_clean_heading(m.group(2)) for m in HEADING_RE.finditer(text)]


def md_to_chapters(text: str) -> list[tuple[str, str]]:
    from book_difficulty import extract

    matches = list(HEADING_RE.finditer(text))
    raw_sections: list[tuple[int, str, str]] = []
    if not matches:
        raw_sections.append((0, "Opening", text))
    else:
        if matches[0].start() > 0:
            raw_sections.append((0, "Opening", text[: matches[0].start()]))
        for i, m in enumerate(matches):
            end = matches[i + 1].start() if i + 1 < len(matches) else len(text)
            raw_sections.append((len(m.group(1)), _clean_heading(m.group(2)), text[m.end():end]))

    parts: list[tuple[str, str]] = []
    parents: list[tuple[int, str]] = []
    carry_tiny = ""
    skip_until_level: int | None = None

    for idx, (level, title, body) in enumerate(raw_sections):
        if level > 0 and skip_until_level is not None:
            if level <= skip_until_level:
                skip_until_level = None
            else:
                continue

        if level > 0:
            while parents and parents[-1][0] >= level:
                parents.pop()

        cleaned = _clean_body(body)
        if extract.NOT_THE_BOOK.match(title) or EXTRA_DROP_RE.match(title):
            if level > 0 and idx + 1 < len(raw_sections) and raw_sections[idx + 1][0] > level:
                skip_until_level = level
            carry_tiny = ""
            continue

        if level > 0 and idx + 1 < len(raw_sections):
            next_level = raw_sections[idx + 1][0]
            if len(cleaned.split()) < 20 and next_level > level:
                if title:
                    parents.append((level, title))
                if cleaned:
                    carry_tiny = f"{carry_tiny}\n\n{cleaned}".strip() if carry_tiny else cleaned
                continue

        if carry_tiny:
            cleaned = f"{carry_tiny}\n\n{cleaned}".strip() if cleaned else carry_tiny
            carry_tiny = ""

        if not cleaned.split():
            continue

        if level > 0 and parents:
            prefix = " — ".join(t for _, t in parents)
            full_title = f"{prefix} — {title}"[:80] if title else prefix[:80]
        else:
            full_title = title[:80]
        parts.append((full_title or "Opening", cleaned))

    if carry_tiny:
        if parts:
            parts[-1] = (parts[-1][0], parts[-1][1] + "\n\n" + carry_tiny)
        else:
            parts.append(("Opening", carry_tiny))

    return extract._merge_small(parts) if parts else []


def classify_form(title: str, raw_text: str, headings: list[str]) -> str:
    words = max(1, len(raw_text.split()))
    smashed_per_10k = len(SMASHED_SPEAKER_RE.findall(raw_text)) / (words / 10_000)
    play_headings = sum(1 for h in headings if PLAY_HEADING_RE.match(h))
    if (
        PLAY_TITLE_RE.search(title)
        or play_headings >= 2
        or any(DRAMATIS_RE.match(h) for h in headings)
        or smashed_per_10k > 30
    ):
        return "play"

    if POETRY_TITLE_RE.search(title):
        return "poetry"

    lines = [
        ln.strip()
        for ln in raw_text.splitlines()
        if ln.strip() and not ln.lstrip().startswith("#")
    ]
    if len(lines) >= 50:
        lengths = sorted(len(ln) for ln in lines)
        median_len = lengths[len(lengths) // 2]
        cap_no_end = sum(
            1 for ln in lines if ln[0].isupper() and ln[-1] not in ".!?\"’”)"
        )
        if median_len < 55 and cap_no_end / len(lines) > 0.40:
            return "poetry"

    if SHORT_FICTION_RE.search(title):
        return "short fiction"
    if NONFICTION_RE.search(title):
        return "non-fiction"
    return "novel / prose"


def load_english_rows() -> list[dict]:
    import pyarrow.parquet as pq

    from book_difficulty import extract

    rows = []
    for p in sorted(SE_DIR.glob("train-*.parquet")):
        rows.extend(pq.read_table(p).to_pylist())
    out = []
    for r in rows:
        se_lang = (r.get("language") or "").strip()
        if se_lang.lower().startswith("en") or not se_lang and extract.detect_language(r.get("text") or "") == "en":
            out.append(r)
    return out


def _atomic_write_json(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    tmp.replace(path)


def _load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}


def _score_row(row: dict, cal_id: str) -> dict:
    from book_difficulty import levels, pipeline

    text = row.get("text") or ""
    headings = extract_raw_headings(text)
    chapters = md_to_chapters(text)
    if not chapters:
        raise ValueError("no chapters left after cleaning")
    form = classify_form(row["title"], text, headings)
    result = pipeline.score_chapters(chapters, "en")
    link = row["link"]
    return {
        "path": link,
        "name": f"{row['title']} - {row['author']}",
        "title": row["title"],
        "author": row["author"],
        "link": link,
        "se_url": se_web_url(link),
        "se_language": row.get("language") or "",
        "form": form,
        "lang": "en",
        "stamp": _version(),
        "calibration": cal_id,
        **result,
        **levels.estimate(result["raw"]),
    }


def _version() -> str:
    from book_difficulty import score
    return f"v{score.VERSION['en']}"


def _scored_links(cat=None) -> set[str]:
    """Books already scored by this version of the English scorer (older ones get re-scored)."""
    from book_difficulty import store
    cat = cat or sys.modules[__name__]
    return {k for k, b in store.load(LIBRARY_FILE, cat.SOURCE).items() if b.get("stamp") == _version()}


def cmd_check_sample(_args) -> None:
    from book_difficulty import cli

    rows = load_english_rows()
    by_title = {}
    for r in rows:
        by_title.setdefault(r["title"].lower(), r)

    wanted = [
        "Pride and Prejudice",
        "The Wonderful Wizard of Oz",
        "Dracula",
        "Frankenstein",
        "Major Barbara",
        "Short Fiction",
    ]
    targets = []
    for name in wanted:
        if name.lower() in by_title:
            if name == "Short Fiction":
                pkd = next(
                    (r for r in rows if r["title"] == "Short Fiction" and "Philip K. Dick" in r["author"]),
                    by_title[name.lower()],
                )
                targets.append(pkd)
            else:
                targets.append(by_title[name.lower()])

    main_lib = cli._load(cli.LIBRARY)
    cal_id = cli._calibration_id("en")
    for row in targets:
        t0 = time.time()
        chapters = md_to_chapters(row["text"])
        rec = _score_row(row, cal_id)
        dt = time.time() - t0
        existing = next(
            (b for b in main_lib.values() if row["title"].lower() in b["name"].lower() and b["lang"] == "en"),
            None,
        )
        ref = f" | local ref={existing['score']:.1f} ({existing['raw']['words']:,}w)" if existing else ""
        print(
            f"{rec['title']} ({rec['author']}) | form={rec['form']} | chapters={len(chapters)} "
            f"| words={rec['raw']['words']:,} | score={rec['score']:.1f}{ref} | {dt:.1f}s"
        )
        print(f"  url: {rec['se_url']}")
        print(f"  dims: {rec['dims']}")
        print(f"  sample headings (last 5): {[t for t, _ in chapters[-5:]]}")


def cmd_worker(args, cat=None) -> None:
    """Score this worker's share of a catalogue. `cat` is the catalogue's module (this one, or gutenberg.py):
    it provides SOURCE, SHARDS_DIR, FAILURES_FILE, load_rows() and score_row(row, cal_id); rows key on "link"."""
    cat = cat or sys.modules[__name__]
    os.environ["OMP_NUM_THREADS"] = "2"
    os.environ["OPENBLAS_NUM_THREADS"] = "2"
    os.environ["MKL_NUM_THREADS"] = "2"
    import torch

    torch.set_num_threads(2)

    from book_difficulty import cli

    k, n = args.worker_id, args.workers
    shard_path = cat.SHARDS_DIR / f"lib-{k}.json"
    fail_path = cat.SHARDS_DIR / f"fail-{k}.json"
    shard = _load_json(shard_path)
    fails = _load_json(fail_path)

    done_links = _scored_links(cat) | set(shard)
    rows = [r for r in cat.load_rows() if r["link"] not in done_links]
    rows.sort(key=lambda r: -len(r.get("text") or ""))
    mine = rows[k::n]
    del rows  # every worker reads the whole catalogue (~1.2 GB of text); keep only its own share
    gc.collect()
    cal_id = cli._calibration_id("en")

    print(f"worker {k}: {len(mine)} books assigned", flush=True)
    for idx, row in enumerate(mine, 1):
        link = row["link"]
        if link in shard:
            continue
        t0 = time.time()
        try:
            shard[link] = cat.score_row(row, cal_id)
            fails.pop(link, None)
            print(
                f"DONE {row['title']} | {shard[link]['form']} | {shard[link]['score']:.1f} | {time.time() - t0:.1f}s",
                flush=True,
            )
        except Exception as e:
            fails[link] = {"title": row.get("title"), "author": row.get("author"), "error": str(e)}
            print(f"FAIL {row['title']}: {e}", flush=True)
        if idx % 10 == 0:
            _atomic_write_json(shard_path, shard)
            if fails:
                _atomic_write_json(fail_path, fails)

    _atomic_write_json(shard_path, shard)
    if fails:
        _atomic_write_json(fail_path, fails)
    elif fail_path.exists():
        fail_path.unlink()
    print(f"worker {k}: finished ({len(shard)} scored, {len(fails)} failed)", flush=True)


def cmd_run(args, cat=None) -> None:
    cat = cat or sys.modules[__name__]
    cat.SHARDS_DIR.mkdir(parents=True, exist_ok=True)
    from book_difficulty import store

    existing = {k: None for k in _scored_links(cat)}
    for p in cat.SHARDS_DIR.glob("lib-*.json"):
        existing.update(_load_json(p))

    all_rows = cat.load_rows()
    remaining = [r for r in all_rows if r["link"] not in existing]
    print(
        f"{cat.SOURCE}: {len(all_rows)} total, {len(existing)} cached, {len(remaining)} to score "
        f"with {args.workers} workers.",
        file=sys.stderr,
        flush=True,
    )

    procs: list[subprocess.Popen[str]] = []
    sel = selectors.DefaultSelector()
    worker_failures = 0
    done_count = len(existing)
    fail_count = 0
    t_start = time.time()

    try:
        if remaining:
            env = {**os.environ, "OMP_NUM_THREADS": "2", "OPENBLAS_NUM_THREADS": "2", "MKL_NUM_THREADS": "2",
                   "PYTORCH_CUDA_ALLOC_CONF": "expandable_segments:True"}  # less GPU memory held per worker
            n_workers = min(args.workers, len(remaining))
            for k in range(n_workers):
                p = subprocess.Popen(
                    [sys.executable, "-u", str(Path(cat.__file__).resolve()), "_worker", str(k), str(n_workers)],
                    stdout=subprocess.PIPE,
                    stderr=subprocess.STDOUT,
                    text=True,
                    env=env,
                )
                procs.append(p)
                if p.stdout:
                    sel.register(p.stdout, selectors.EVENT_READ, k)

            while sel.get_map():
                for key, _ in sel.select(timeout=5.0):
                    line = key.fileobj.readline()
                    if not line:
                        sel.unregister(key.fileobj)
                        key.fileobj.close()
                        continue
                    line = line.rstrip()
                    if line.startswith("DONE "):
                        done_count += 1
                        if done_count % 100 == 0 or done_count == len(all_rows):
                            elapsed = time.time() - t_start
                            print(
                                f"progress: {done_count}/{len(all_rows)} scored ({fail_count} failed) in {elapsed / 60:.1f}m",
                                file=sys.stderr,
                                flush=True,
                            )
                    elif line.startswith("FAIL "):
                        fail_count += 1
                        print(line, file=sys.stderr, flush=True)

            for p in procs:
                rc = p.wait()
                if rc != 0:
                    worker_failures += 1
                    print(f"worker pid={p.pid} exited with code {rc}", file=sys.stderr, flush=True)
    finally:
        sel.close()
        for p in procs:
            if p.poll() is None:
                p.terminate()
        for p in procs:
            if p.poll() is None:
                try:
                    p.wait(timeout=5)
                except subprocess.TimeoutExpired:
                    p.kill()

    for p in sorted(cat.SHARDS_DIR.glob("lib-*.json")):
        store.save_all(LIBRARY_FILE, _load_json(p).values(), cat.SOURCE)
    merged = store.load(LIBRARY_FILE, cat.SOURCE)

    failures = _load_json(cat.FAILURES_FILE)
    for p in sorted(cat.SHARDS_DIR.glob("fail-*.json")):
        failures.update(_load_json(p))
    if failures:
        _atomic_write_json(cat.FAILURES_FILE, failures)
    elif cat.FAILURES_FILE.exists():
        cat.FAILURES_FILE.unlink()

    if worker_failures == 0:
        shutil.rmtree(cat.SHARDS_DIR, ignore_errors=True)

    print(
        f"Finished in {(time.time() - t_start) / 60:.1f}m: {len(merged)}/{len(all_rows)} scored, "
        f"{len(failures)} book failures, {worker_failures} worker errors.",
        file=sys.stderr,
        flush=True,
    )
    if worker_failures:
        sys.exit(1)


load_rows = load_english_rows  # the names cmd_run / cmd_worker look up on a catalogue module
score_row = _score_row


def main() -> None:
    p = argparse.ArgumentParser()
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("check-sample").set_defaults(func=cmd_check_sample)
    r = sub.add_parser("run")
    r.add_argument("--workers", type=int, default=10)
    r.set_defaults(func=cmd_run)
    w = sub.add_parser("_worker")
    w.add_argument("worker_id", type=int)
    w.add_argument("workers", type=int)
    w.set_defaults(func=cmd_worker)
    args = p.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
