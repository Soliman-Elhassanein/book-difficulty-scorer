"""books: rate the books you finish, and find the ones just above your level (English and Arabic).

  books finished FILE RATING   you finished FILE; RATING = how hard it felt, 0-100 (50 = just right)
  books check FILE             score FILE and say how it fits your level
  books next [FOLDER]          score every book in FOLDER (default: data/books/) and list the good stretches
  books level                  show your level per language and the books you rated
  books test en|ar             5-minute vocabulary test: a starting level before you've rated anything
  books report [FOLDER]        write one results table per language (default: results/);
                               --books DIR limits it to the books in DIR
"""
import argparse
import datetime
import hashlib
import json
import re
import sys
from pathlib import Path

from . import extract, pipeline, reader, score, store

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
PERSONAL = ROOT / "personal"  # your ratings and test results; its own git repo, ignored by this one
LIBRARY, RATINGS, TESTS = DATA / "library.db", PERSONAL / "ratings.json", PERSONAL / "tests.json"
LANG_NAMES = {"en": "English", "ar": "Arabic"}
DIM_ORDER = ["vocabulary", "word_load", "syntax", "variety", "cohesion", "predictability",
             "morphology", "tashkeel", "register", "readability", "length"]
DIM_NOTES = {
    "vocabulary": "rare words",
    "word_load": "abstract or late-learned words",
    "syntax": "long or nested sentences",
    "variety": "many different words",
    "cohesion": "ideas loosely linked",
    "predictability": "dense or unusual phrasing",
    "morphology": "packed word forms",
    "tashkeel": "unvoweled words with several readings",
    "register": "dialect or classical text",
    "readability": "sentence difficulty from the neural readability model",
    "length": "long book",
}


def _load(path: Path) -> dict:
    if path.suffix == ".db":
        return store.load(path)
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}


def _save(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")  # write then rename, so a crash can't leave half a file
    tmp.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    tmp.replace(path)


def _stamp(path: Path, lang: str) -> str:
    """Changes when the file or this language's scoring code changes."""
    return f"v{score.VERSION[lang]}:{path.stat().st_size}:{path.stat().st_mtime_ns}"


def _calibration_id(lang: str) -> str:
    """Changes when this language's calibration changes (recalibrating Arabic keeps English scores)."""
    return hashlib.sha1(json.dumps(score.config(lang), sort_keys=True).encode()).hexdigest()[:8]


def analyze(path: Path, library: dict) -> dict:
    """Score a book, reusing the saved result if nothing changed."""
    key = str(path.resolve())
    saved = library.get(key, {})
    if saved and saved.get("stamp") == _stamp(path, saved["lang"]):
        if saved.get("calibration") == _calibration_id(saved["lang"]):
            return saved
        if all("raw" in s for s in saved["sections"]):  # only the calibration changed: redo the math only
            library[key] = {**saved, **score.rescore(saved, saved["lang"]), "calibration": _calibration_id(saved["lang"])}
            store.save(LIBRARY, library[key])
            return library[key]
    print(f"scoring {path.name} (a full book takes one to a few minutes) ...", file=sys.stderr)
    chapters = extract.read_chapters(path)
    lang = extract.detect_language(" ".join(t for _, t in chapters[:5]))
    result = pipeline.score_chapters(chapters, lang)
    library[key] = {"path": key, "name": path.stem, "lang": lang, "stamp": _stamp(path, lang),
                    "calibration": _calibration_id(lang), **result}
    store.save(LIBRARY, library[key])
    return library[key]


def _words(n: int) -> str:
    """Frequency ranks stop at the 100,000-word list; beyond it the rank is a placeholder."""
    return f"{n:,}" if n <= 100_000 else "over 100,000"


def _bar(value: float) -> str:
    full = round(value / 10)
    return "█" * full + "░" * (10 - full)


def _report(book: dict, ratings: dict, library: dict, tests: dict) -> None:
    lang = book["lang"]
    print(f"\n{_title(book)} — {LANG_NAMES[lang]}, {book['raw']['words']:,} words")
    print(f"  Book difficulty: {book['score']:.0f}/100", end="")
    lvl = reader.level(lang, ratings, library, tests)
    feel = reader.predicted_feel(book, ratings, library, tests)
    if feel is None:
        print(f"\n  Your level: unknown. Rate a finished {LANG_NAMES[lang]} book (books finished FILE RATING)"
              f" or take the test (books test {lang}).")
    else:
        value, source = feel
        print(f"    Your level ({LANG_NAMES[lang]}): {lvl:.0f}")
        print(f"  Verdict: {reader.verdict(value).upper()}; should feel about {value:.0f}/100 ({source})")
        known = reader.vocab_size(lang, ratings, library, tests)
        if known:
            print(f"  Words you likely know: {100 * reader.coverage_at(book, known):.1f}%"
                  f"  (98%+ is comfortable; you know roughly {known:,.0f} words)")
    print(f"  Needs about {_words(book['raw']['n95'])} known words to cover 95% of it, {_words(book['raw']['n98'])} for 98%")
    weights = score.config(lang)["weights"]
    ranked = [d for d in DIM_ORDER if d in book["dims"] and d in weights]
    # the dimension adding the most to the score: its weight times its value
    top = max(ranked, key=lambda d: weights[d] * book["dims"][d]) if ranked else None
    for d in DIM_ORDER:
        if d not in book["dims"]:
            continue
        note = f"  ← biggest factor: {DIM_NOTES[d]}" if d == top else ""
        print(f"  {d.replace('_', ' ').capitalize():<15}{_bar(book['dims'][d])}  {book['dims'][d]:3.0f}{note}")
    if lang == "ar":
        raw = book["raw"]
        print(f"  Voweled words: {100 * raw['voweled']:.0f}%    Dialect (non-MSA) text: "
              f"{'n/a' if raw.get('dialect') is None else f'{100 * raw["dialect"]:.0f}%'}")
    if book["sections"]:
        hard = max(book["sections"], key=lambda s: s["score"])
        easy = min(book["sections"], key=lambda s: s["score"])
        print(f"  Hardest part: {hard['title']} ({hard['score']:.0f}/100); easiest: {easy['title']} ({easy['score']:.0f})")


def cmd_finished(args) -> None:
    if not 0 <= args.rating <= 100:
        sys.exit("RATING must be 0-100 (50 = just right)")
    library, ratings, tests = _load(LIBRARY), _load(RATINGS), _load(TESTS)
    book = analyze(args.file, library)
    ratings[book["path"]] = {"rating": args.rating, "date": datetime.datetime.now().isoformat()}
    _save(RATINGS, ratings)
    print(f"Saved: {_title(book)} felt {args.rating}/100 (book difficulty {book['score']:.0f}).")
    lvl = reader.level(book["lang"], ratings, library, tests)
    n = len(reader._rated(book["lang"], ratings, library))
    more = (f" {reader.PERSONAL_MIN - n} more rating(s) and the tool learns which dimensions matter to you."
            if n < reader.PERSONAL_MIN else " Your personal model is active.")
    print(f"Your {LANG_NAMES[book['lang']]} level is now {lvl:.0f}.{more}")


def cmd_check(args) -> None:
    library = _load(LIBRARY)
    _report(analyze(args.file, library), _load(RATINGS), library, _load(TESTS))


def cmd_next(args) -> None:
    library, ratings, tests = _load(LIBRARY), _load(RATINGS), _load(TESTS)
    files = sorted(p for p in args.folder.glob("*") if p.suffix.lower() in extract.SUPPORTED)
    if not files:
        sys.exit(f"No books in {args.folder}/ ({', '.join(extract.SUPPORTED)})")
    books = []
    for f in files:
        try:
            books.append(analyze(f, library))
        except Exception as e:  # one bad file shouldn't stop the list
            print(f"  skipped {f.name}: {e}", file=sys.stderr)
    for lang in LANG_NAMES:
        unread = [b for b in books if b["lang"] == lang and b["path"] not in ratings]
        if not unread:
            continue
        lvl = reader.level(lang, ratings, library, tests)
        print(f"\n== {LANG_NAMES[lang]} ==  your level: {'unknown' if lvl is None else f'{lvl:.0f}'}")
        rows = []
        for b in unread:
            feel = reader.predicted_feel(b, ratings, library, tests)
            rows.append((feel[0] if feel else b["score"], b, feel))
        for value, b, feel in sorted(rows, key=lambda r: r[0]):
            if feel is None:
                print(f"    {b['score']:5.1f}  {_title(b)}")
                continue
            v = reader.verdict(value)
            mark = "→ " if v.startswith("slightly harder") else "  "
            print(f"{mark}{b['score']:5.1f}  {_title(b)}  {v}, should feel ~{value:.0f}")


def cmd_level(args) -> None:
    library, ratings, tests = _load(LIBRARY), _load(RATINGS), _load(TESTS)
    shown = False
    for lang, name in LANG_NAMES.items():
        lvl = reader.level(lang, ratings, library, tests)
        if lvl is None:
            continue
        shown = True
        print(f"\n{name} level: {lvl:.0f}")
        known = reader.vocab_size(lang, ratings, library, tests)
        if known:
            print(f"  Words you know: roughly {known:,.0f}")
        if lang in tests:
            t = tests[lang]
            print(f"  Vocabulary test: {t['size']:,.0f} words ({t['date'][:10]})")
        rated = reader._rated(lang, ratings, library)
        for b, r in rated:
            print(f"  felt {r['rating']:3}  book {b['score']:5.1f}  {_title(b)}  ({r['date'][:10]})")
        print(f"  Model: {'personal' if len(rated) >= reader.PERSONAL_MIN else 'simple'} ({len(rated)} ratings)")
    if not shown:
        print("No ratings yet. After you finish a book: books finished FILE RATING  (or: books test en|ar)")


def cmd_test(args) -> None:
    from . import vocabtest
    size = vocabtest.run(args.lang)
    if size is None:
        print("Stopped; nothing saved.")
        return
    tests = _load(TESTS)
    tests[args.lang] = {"size": size, "date": datetime.datetime.now().isoformat()}
    _save(TESTS, tests)
    lvl = reader.level(args.lang, _load(RATINGS), _load(LIBRARY), tests)
    print(f"\nYou know roughly {size:,.0f} {LANG_NAMES[args.lang]} words. Your level is now {lvl:.0f}.")


REPORT_NOTES = {
    "en": ("Translations are scored as the English text, not the original. Vocabulary uses content-word rarity, "
           "polysyllables and word prevalence; word load uses age of acquisition and concreteness; readability "
           "uses the ReadABERT CEFR sentence model."),
    "ar": ("Vocabulary uses content-word SAMER levels and hard/unknown-word share. Sentences are split without "
           "relying on punctuation (ARASEG), register combines dialect and Classical Arabic frequency contrast, "
           "and readability uses CAMeL Lab's BAREC sentence model."),
}


def _title(book: dict) -> str:
    """The book's file name without download-site tags ("(Z-Library)", "- libgen.li", "(z-lib.org)"),
    empty "(—)" and copy markers ("(1)"), and with underscores as spaces."""
    name = book["name"].replace("_", " ")
    name = re.sub(r"\s*\([^()]*\b(?:z-?lib|libgen|1lib)[^()]*\)|\s*-\s*libgen\.\w+|\s*\((?:—|-|\d)\)", "", name, flags=re.I)
    return " ".join(name.split())


def _report_table(lang: str, library: dict, ratings: dict, tests: dict, hide: set = frozenset()) -> tuple[str, int] | None:
    """`hide`: books that set your level but aren't listed (rated books outside the folder being reported)."""
    books = sorted((b for b in library.values() if b["lang"] == lang and b["path"] not in hide), key=lambda b: b["score"])
    if not books:
        return None
    name, weights = LANG_NAMES[lang], score.config(lang)["weights"]
    lvl = reader.level(lang, ratings, library, tests)
    counted = [d for d in DIM_ORDER if d != "length" and d in weights and any(d in b["dims"] for b in books)]
    rated = [b for b in library.values() if b["lang"] == lang and b["path"] in ratings]
    lines = [f"# {name} book scores", ""]
    if lvl is None:
        lines += [f"{len(books)} {name} books. **No {name} level yet**, so there are no verdicts: rate a finished "
                  f"{name} book (`books finished FILE RATING`) or take the test (`books test {lang}`).", ""]
    else:
        anchor = "; ".join(f"*{_title(b)}* rated {ratings[b['path']]['rating']}" for b in rated) or "your vocabulary test"
        stretch = [_title(b) for b in books if b["path"] not in ratings
                   and reader.verdict(reader.predicted_feel(b, ratings, library, tests)[0]).startswith("slightly")]
        lines += [f"{len(books)} {name} books. Your {name} level is **{lvl:.0f}** (from {anchor}).", "",
                  f"**Stretch books now (5–15 points above your level):** {', '.join(stretch) or 'none in this list'}.", ""]
    lines += ["Scores are 0–100, higher = harder. Book score weights: "
              + ", ".join(f"{d} {weights[d]:.2f}" for d in sorted(counted, key=lambda d: -weights[d]))
              + f", length {score.LENGTH_WEIGHT:.2f}. "
              "\"Should feel\" is the predicted rating for you (50 = just right). " + REPORT_NOTES[lang], ""]
    head = ["#", "Book", "Score", "Verdict for you", "Should feel"] + [d.replace("_", " ").capitalize() for d in counted] \
        + (["Voweled", "Dialect"] if lang == "ar" else []) + ["Words", "Hardest part"]
    lines += ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)]
    for i, b in enumerate(books, 1):
        feel = reader.predicted_feel(b, ratings, library, tests)
        if b["path"] in ratings:
            verdict = f"*rated {ratings[b['path']]['rating']}*"
        elif feel:
            verdict = reader.verdict(feel[0])
            verdict = f"**{verdict}**" if verdict.startswith("slightly") else verdict
        else:
            verdict = "–"
        hard = max(b["sections"], key=lambda s: s["score"]) if b["sections"] else None
        cells = [str(i), _title(b), f"{b['score']:.1f}", verdict, f"{feel[0]:.0f}" if feel else "–"]
        cells += [f"{b['dims'][d]:.0f}" if d in b["dims"] else "–" for d in counted]
        if lang == "ar":
            dialect = b["raw"].get("dialect")
            cells += [f"{100 * b['raw']['voweled']:.0f}%", "–" if dialect is None else f"{100 * dialect:.0f}%"]
        cells += [f"{b['raw']['words']:,}", f"{hard['title'][:40]} ({hard['score']:.0f})" if hard else "–"]
        lines.append("| " + " | ".join(c.replace("|", "/") for c in cells) + " |")
    return "\n".join(lines) + "\n", len(books)


def cmd_report(args) -> None:
    library, ratings, tests = _load(LIBRARY), _load(RATINGS), _load(TESTS)
    if args.books:  # only the books in one folder; the level still comes from all your ratings
        shelf = {str(p.resolve()) for p in args.books.iterdir()}
        library = {k: v for k, v in library.items() if k in shelf or k in ratings}
        ratings_only = {k for k in library if k not in shelf}
    else:
        ratings_only = set()
    args.folder.mkdir(parents=True, exist_ok=True)
    for lang, name in LANG_NAMES.items():
        found = _report_table(lang, library, ratings, tests, hide=ratings_only)
        if found:
            table, count = found
            out = args.folder / f"{name.lower()}-books.md"
            out.write_text(table, encoding="utf-8")
            print(f"wrote {out} ({count} books)")


def main(argv: list[str] | None = None) -> None:
    p = argparse.ArgumentParser(prog="books", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("finished", help="rate a book you finished")
    s.add_argument("file", type=Path)
    s.add_argument("rating", type=int, help="how hard it felt, 0-100 (50 = just right)")
    s.set_defaults(func=cmd_finished)
    s = sub.add_parser("check", help="score a book and compare it to your level")
    s.add_argument("file", type=Path)
    s.set_defaults(func=cmd_check)
    s = sub.add_parser("next", help="list books in a folder by how well they stretch you")
    s.add_argument("folder", type=Path, nargs="?", default=DATA / "books")
    s.set_defaults(func=cmd_next)
    sub.add_parser("level", help="show your level per language").set_defaults(func=cmd_level)
    s = sub.add_parser("test", help="vocabulary test for a starting level")
    s.add_argument("lang", choices=list(LANG_NAMES))
    s.set_defaults(func=cmd_test)
    s = sub.add_parser("report", help="write one results table per language")
    s.add_argument("folder", type=Path, nargs="?", default=ROOT / "results")
    s.add_argument("--books", type=Path, help="only list the books in this folder")
    s.set_defaults(func=cmd_report)
    args = p.parse_args(argv)
    if getattr(args, "file", None) and not args.file.exists():
        sys.exit(f"No such file: {args.file}")
    try:
        args.func(args)
    except ValueError as e:
        sys.exit(str(e))


if __name__ == "__main__":
    main()
