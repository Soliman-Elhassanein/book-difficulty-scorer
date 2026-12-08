"""Genres and reader ratings from public catalogues, joined onto results/library.db.

  uv run python -m book_difficulty.catalogs     download what's missing, load the catalogues, match the books

Raw copies go to data/catalogs/:
  standard-ebooks-subjects.json  the 19 Standard Ebooks subjects and the books listed under each
  pg_catalog.csv                 Project Gutenberg catalogue: subjects and bookshelves for ~75k books
  goodbooks-10k/                 the 10,000 most-rated Goodreads books, with ratings and user tags (CC BY-SA 4.0)
  openlibrary/                   one cached Open Library search per local book (subjects and ratings, also post-2017)

In library.db:
  gutenberg   table, every catalogue book (id, title, authors, language, issued, subjects, bookshelves)
  goodreads   table, the 10k books (goodreads_id, title, authors, year, isbn, rating, ratings_count, tags)
  books       gains genres (every source's labels in one lowercase list), rating / rating_count / rating_source
              (Goodreads, else Open Library with 20+ ratings), and each source's own columns: se_subjects,
              gutenberg_id/_subjects/_shelves, goodreads_id/_rating/_ratings/_tags, openlibrary_key/_subjects/_rating/_ratings
"""
import csv
import difflib
import html
import json
import re
import sqlite3
import sys
import time
import unicodedata
import zipfile
from collections import defaultdict
from contextlib import closing
from pathlib import Path

import requests

from . import store

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "catalogs"
LIBRARY = ROOT / "results" / "library.db"
HEADERS = {"User-Agent": "book-difficulty-scorer/1.0 (catalogue matching)"}
SE_SUBJECTS = ["adventure", "autobiography", "biography", "childrens", "comedy", "drama", "fantasy", "fiction",
               "horror", "memoir", "mystery", "nonfiction", "philosophy", "poetry", "satire", "science-fiction",
               "shorts", "spirituality", "travel"]
GUTENBERG_URL = "https://www.gutenberg.org/cache/epub/feeds/pg_catalog.csv"
GOODBOOKS_URL = "https://raw.githubusercontent.com/zygmuntz/goodbooks-10k/master/{}"
OPENLIBRARY_URL = "https://openlibrary.org/search.json"
# Goodreads shelves that say what the reader did with the book, not what it is
NOT_GENRE = re.compile(r"\d|^(to-?read|currently|default|favou?rites?|fav|owned|own|my-|books-i|i-own|library|kindle|"
                       r"e-?books?|audio|re-?read|wish|to-buy|read-|did-not|dnf|abandoned|shelfari|book-club|"
                       r"bookclub|maybe|have|series|novels?$|books?$|reviewed|borrowed|gave-up|unfinished)")
MAX_LABELS = 12   # labels per source in the combined genres list
MIN_RATINGS = 20  # fewer Open Library ratings than this are too few to trust (one 5-star rating = 5.0)
ADDED = ["genres", "rating", "rating_count", "rating_source", "se_subjects", "gutenberg_id", "gutenberg_subjects",
         "gutenberg_shelves", "goodreads_id", "goodreads_rating", "goodreads_ratings", "goodreads_tags",
         "openlibrary_key", "openlibrary_subjects", "openlibrary_rating", "openlibrary_ratings"]


def _get(url: str, **params) -> requests.Response:
    for attempt in range(4):
        try:
            r = requests.get(url, params=params or None, headers=HEADERS, timeout=60)
            if r.status_code < 500 and r.status_code != 429:
                r.raise_for_status()
                return r
        except requests.ConnectionError:
            pass
        time.sleep(2 ** attempt)
    raise RuntimeError(f"could not fetch {url}")


def _download(url: str, path: Path) -> Path:
    if not path.exists():
        print(f"downloading {path.name} ...", file=sys.stderr)
        path.parent.mkdir(parents=True, exist_ok=True)
        tmp = path.with_suffix(path.suffix + ".part")
        tmp.write_bytes(_get(url).content)
        tmp.replace(path)
    return path


def download() -> None:
    _download(GUTENBERG_URL, RAW / "pg_catalog.csv")
    for name in ("books.csv", "book_tags.csv", "tags.csv"):
        _download(GOODBOOKS_URL.format(name), RAW / "goodbooks-10k" / name)
    path = RAW / "standard-ebooks-subjects.json"
    if not path.exists():
        print("downloading Standard Ebooks subject lists ...", file=sys.stderr)
        subjects = {}
        for s in SE_SUBJECTS:
            urls, page = set(), 1
            while True:
                html = _get(f"https://standardebooks.org/subjects/{s}", **{"per-page": 48, "page": page}).text
                found = set(re.findall(r'href="(/ebooks/[^"/]+/[^"/]+(?:/[^"/]+)*)"', html)) - urls
                if not found:
                    break
                urls |= found
                page += 1
                time.sleep(0.5)
            subjects[s] = sorted(urls)
            print(f"  {s}: {len(urls)} books", file=sys.stderr)
        path.write_text(json.dumps(subjects, indent=1), encoding="utf-8")


# ---- titles and authors ----

def _norm(text: str) -> str:
    text = re.sub(r"['\u2018\u2019`]", "", text or "")  # "Alice's" and "Alice’s" both become "alices"
    text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode().lower().replace("&", " and ")
    text = re.sub(r"[^a-z0-9 ]+", " ", text)
    return re.sub(r"^(the|a|an) ", "", " ".join(text.split()))


def _main_title(title: str) -> str:
    """'The Shadow of the Wind (The Cemetery of Forgotten Books, #1)' -> 'shadow of wind'-like key, no subtitle."""
    title = re.split(r"[\n:;]| \(|\[| - ", title or "")[0]
    return _norm(title)


def _surnames(authors: str) -> set[str]:
    """Last names, from 'Dostoyevsky, Fyodor, 1821-1881; Garnett, Constance' or 'Fyodor Dostoevsky, Richard Pevear'."""
    names = set()
    for part in re.split(r";|\band\b|&|/", authors or ""):
        part = re.sub(r"\[.*?\]|\(.*?\)|\d{3,4}\??-?\d{0,4}\??", "", part).strip(" ,.")
        if not part:
            continue
        if "," in part and len(part.split(",")[0].split()) == 1:  # "Last, First" (Gutenberg)
            names.add(_norm(part.split(",")[0]))
        else:
            names |= {_norm(p.split()[-1]) for p in part.split(",") if p.split()}
    return {n for n in names if len(n) > 2}


def _same_author(a: set[str], b: set[str]) -> bool:
    """Surnames match, allowing transliteration drift (Dostoevsky / Dostoyevsky)."""
    return any(x == y or difflib.SequenceMatcher(None, x, y).ratio() >= 0.8 for x in a for y in b)


def _epub_meta(path: Path) -> tuple[str, str] | None:
    try:
        with zipfile.ZipFile(path) as z:
            opf_path = re.search(r'full-path="([^"]+)"', z.read("META-INF/container.xml").decode("utf-8", "ignore")).group(1)
            opf = z.read(opf_path).decode("utf-8", "ignore")
    except (OSError, KeyError, AttributeError, zipfile.BadZipFile):
        return None
    title = re.search(r"<dc:title[^>]*>(.*?)</dc:title>", opf, re.S)
    creators = re.findall(r"<dc:creator[^>]*>(.*?)</dc:creator>", opf, re.S)
    if not title or re.fullmatch(r"\w+, \w+", title.group(1).strip()):  # missing, or an author name ("Huxley, Aldous")
        return None
    clean = html.unescape(re.sub(r"<[^>]+>|\s+", " ", title.group(1)).strip())
    return clean, html.unescape("; ".join(c.strip() for c in creators[:2]))


def _from_name(book: dict) -> tuple[str, str]:
    from .cli import _title
    name = re.sub(r"\s*\((?:\d{4}|[^()]*\d{4}[^()]*)\)", "", _title(book))  # "(2016)", "(2005, Thomas Nelson)"
    name = re.sub(r"\s*\((?:Penguin Classics|essay)\)| v\d+(\.\d+)?", "", name)
    if m := re.match(r"(\w+, \w+(?: \w\.?)?)\s*\((.+)\)\s*$", name):  # "Last, First (Title)"
        return m.group(2), m.group(1)
    if m := re.match(r"(.+?)\s*\(([^()]+)\)\s*$", name):  # "Title (Author)"
        return m.group(1), m.group(2)
    if " - " in name:  # "Title - Author" (books folder) or "Author - Title"
        a, b = name.rsplit(" - ", 1) if name.count(" - ") == 1 else name.split(" - ", 1)
        return (b, a) if len(a.split()) <= 3 and (len(b.split()) > 3 or "," in a) else (a, b)
    return name, ""


def title_authors(book: dict) -> list[tuple[str, str]]:
    """Guesses at (title, author) for a scored book, best first: the catalogue's own fields, the epub's
    metadata, then the file name (epub metadata is sometimes a series label like "Cemetery of Forgotten Books 01")."""
    if book.get("title") and book.get("author"):  # Standard Ebooks rows
        return [(book["title"], book["author"])]
    path = Path(book["path"])
    found = []
    if path.suffix.lower() == ".epub" and path.exists() and (meta := _epub_meta(path)):
        found.append(meta)
    if (guess := _from_name(book)) not in found:
        found.append(guess)
    return found


def _short(title: str) -> str:
    """The title without subtitle, series or edition notes, keeping its spelling: for search queries."""
    return re.split(r"[\n:;\[]| \(| - ", title)[0].strip(" _")


# ---- catalogues into the database ----

def _load_gutenberg(db: sqlite3.Connection) -> None:
    db.execute("DROP TABLE IF EXISTS gutenberg")
    db.execute("CREATE TABLE gutenberg (id INTEGER PRIMARY KEY, title TEXT, authors TEXT, language TEXT, "
               "issued TEXT, subjects TEXT, bookshelves TEXT, locc TEXT)")
    with open(RAW / "pg_catalog.csv", encoding="utf-8", newline="") as f:
        rows = [(int(r["Text#"]), r["Title"], r["Authors"], r["Language"], r["Issued"], r["Subjects"],
                 r["Bookshelves"], r["LoCC"]) for r in csv.DictReader(f) if r["Type"] == "Text"]
    db.executemany("INSERT INTO gutenberg VALUES (?, ?, ?, ?, ?, ?, ?, ?)", rows)


def _load_goodreads(db: sqlite3.Connection) -> None:
    gb = RAW / "goodbooks-10k"
    with open(gb / "tags.csv", encoding="utf-8") as f:
        tag_names = {r["tag_id"]: r["tag_name"] for r in csv.DictReader(f)}
    tags = defaultdict(list)
    with open(gb / "book_tags.csv", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            tags[r["goodreads_book_id"]].append((int(r["count"]), tag_names.get(r["tag_id"], "")))
    db.execute("DROP TABLE IF EXISTS goodreads")
    db.execute("CREATE TABLE goodreads (goodreads_id INTEGER PRIMARY KEY, title TEXT, original_title TEXT, "
               "authors TEXT, year INTEGER, isbn13 TEXT, language TEXT, rating REAL, ratings_count INTEGER, tags TEXT)")
    with open(gb / "books.csv", encoding="utf-8") as f:
        rows = []
        for r in csv.DictReader(f):
            top = [t for _, t in sorted(tags[r["goodreads_book_id"]], reverse=True) if t and not NOT_GENRE.search(t)]
            year = r["original_publication_year"]
            isbn = r["isbn13"]
            rows.append((int(r["goodreads_book_id"]), r["title"], r["original_title"], r["authors"],
                         int(float(year)) if year else None,
                         f"{float(isbn):.0f}" if isbn and isbn[0].isdigit() else None, r["language_code"],
                         float(r["average_rating"]), int(r["ratings_count"]), "; ".join(top[:20])))
    db.executemany("INSERT INTO goodreads VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)", rows)


def _openlibrary(title: str, author: str) -> dict | None:
    title = _short(title)
    key = re.sub(r"[^a-z0-9]+", "-", _norm(f"{title} {author}"))[:120] or "untitled"
    path = RAW / "openlibrary" / f"{key}.json"
    if not path.exists():
        params = {"title": title, "fields": "key,title,author_name,subject,ratings_average,ratings_count", "limit": 5}
        if author:
            params["author"] = author.split(";")[0]
        r = _get(OPENLIBRARY_URL, **params)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(r.text, encoding="utf-8")
        time.sleep(1)  # Open Library asks for no more than about one request a second
    docs = json.loads(path.read_text(encoding="utf-8")).get("docs", [])
    want = _main_title(title)
    for d in docs:
        if difflib.SequenceMatcher(None, want, _main_title(d.get("title", ""))).ratio() >= 0.85:
            return d
    return None


def _genre_labels(*lists: list[str]) -> str:
    seen = []
    for labels in lists:
        for label in labels:
            label = re.sub(r"^category: ", "", label.strip().lower()).replace("-", " ")
            if label and label not in seen:
                seen.append(label)
    return "; ".join(seen)


def match() -> None:
    """Load both catalogues into the database and fill the genre and rating columns on every scored book."""
    with closing(store._connect(LIBRARY)) as db, db:
        _load_gutenberg(db)
        _load_goodreads(db)
        gut = defaultdict(list)
        for r in db.execute("SELECT * FROM gutenberg WHERE language = 'en' ORDER BY id"):
            gut[_main_title(r["title"])].append(r)
        good = defaultdict(list)
        for r in db.execute("SELECT * FROM goodreads"):
            for t in {_main_title(r["title"]), _main_title(r["original_title"])} - {""}:
                good[t].append(r)
        # each book's GitHub repo is named like its site path: /ebooks/author/title[/translator] -> author_title[_translator]
        se_exact, se_titles = defaultdict(set), defaultdict(set)
        for subject, urls in json.loads((RAW / "standard-ebooks-subjects.json").read_text()).items():
            for url in urls:
                parts = url.split("/")
                se_exact["_".join(parts[2:])].add(subject)
                se_titles[parts[3]].add((parts[2], subject))

        store._add_columns(db, "books", ["title", "author", "link"])  # set on Standard Ebooks rows only
        books = db.execute("SELECT id, path, name, source, lang, title, author, link FROM books").fetchall()
        store._add_columns(db, "books", ADDED)
        counts = defaultdict(int)
        for i, b in enumerate(books, 1):
            book = {k: v for k, v in dict(b).items() if v is not None}
            guesses = [(_main_title(t), _surnames(a), t, a) for t, a in title_authors(book)]
            row = {}
            if b["link"]:
                repo = b["link"].rstrip("/").split("/")[-1]
                labels = se_exact.get(repo)
                if not labels:  # the site renamed the author (khalil-gibran -> kahlil-gibran) or dropped a translator
                    found = {(a, sub) for slug, pairs in se_titles.items() if f"_{slug}" in f"_{repo}" for a, sub in pairs}
                    close = {a for a, _ in found if difflib.SequenceMatcher(None, a, repo.split("_")[0]).ratio() >= 0.7}
                    labels = {sub for a, sub in found if a in close}
                row["se_subjects"] = "; ".join(sorted(labels)) or None
            g = next((r for key, surnames, _, _ in guesses for r in gut.get(key, [])
                      if not surnames or _same_author(surnames, _surnames(r["authors"]))), None) \
                if b["lang"] == "en" else None
            if g:
                row |= {"gutenberg_id": g["id"], "gutenberg_subjects": g["subjects"], "gutenberg_shelves": g["bookshelves"]}
            gr = next((r for key, surnames, _, _ in guesses for r in good.get(key, [])
                       if surnames and _same_author(surnames, _surnames(r["authors"]))), None)
            if gr:
                row |= {"goodreads_id": gr["goodreads_id"], "goodreads_rating": gr["rating"],
                        "goodreads_ratings": gr["ratings_count"], "goodreads_tags": gr["tags"]}
            if b["source"] == "local":
                ol = next((d for _, _, t, a in guesses if (d := _openlibrary(t, a))), None)
                if ol:
                    row |= {"openlibrary_key": ol["key"], "openlibrary_subjects": "; ".join(ol.get("subject", [])[:25]),
                            "openlibrary_rating": round(ol["ratings_average"], 2) if ol.get("ratings_average") else None,
                            "openlibrary_ratings": ol.get("ratings_count")}
            shelves = [s for s in (row.get("gutenberg_shelves") or "").split("; ") if s.startswith("Category:")]
            row["genres"] = _genre_labels((row.get("se_subjects") or "").split("; "), shelves,
                                          (row.get("goodreads_tags") or "").split("; ")[:MAX_LABELS],
                                          (row.get("openlibrary_subjects") or "").split("; ")[:MAX_LABELS]) or None
            # one rating to search by: Goodreads where we have it, else Open Library if enough people rated it
            if row.get("goodreads_rating"):
                row |= {"rating": row["goodreads_rating"], "rating_count": row["goodreads_ratings"], "rating_source": "goodreads"}
            elif (row.get("openlibrary_ratings") or 0) >= MIN_RATINGS:
                row |= {"rating": row["openlibrary_rating"], "rating_count": row["openlibrary_ratings"],
                        "rating_source": "openlibrary"}
            for k in ("se_subjects", "gutenberg_id", "goodreads_id", "openlibrary_key", "genres", "rating"):
                counts[(b["source"], k)] += bool(row.get(k))
            cols = list(row) + [c for c in ADDED if c not in row]  # clear what no longer matches
            db.execute(f"UPDATE books SET {', '.join(f'{c} = ?' for c in cols)} WHERE id = ?",
                       [row.get(c) for c in cols] + [b["id"]])
            if i % 200 == 0:
                print(f"  matched {i}/{len(books)}", file=sys.stderr)
        totals = defaultdict(int)
        for (source,) in db.execute("SELECT source FROM books"):
            totals[source] += 1
        for source, n in totals.items():
            found = ", ".join(f"{k} {counts[(source, k)]}" for k in ("genres", "rating", "se_subjects", "gutenberg_id",
                                                                       "goodreads_id", "openlibrary_key"))
            print(f"{source}: {n} books; with {found}")


if __name__ == "__main__":
    download()
    match()
