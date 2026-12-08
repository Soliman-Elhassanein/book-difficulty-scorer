"""Turn a book file into chapters of plain text, and tell which language it is in."""
import html
import posixpath
import re
import unicodedata
import zipfile
from pathlib import Path

SUPPORTED = (".txt", ".epub", ".pdf", ".mobi", ".azw", ".azw3")
PG_START = re.compile(r"(?im)^\*{3}\s*START OF (?:THIS|THE) PROJECT GUTENBERG[^\n]*\*{3}\s*$")
PG_END = re.compile(
    r"(?im)^(?:\*{3}\s*END OF (?:THIS|THE) PROJECT GUTENBERG[^\n]*\*{3}|End of (?:the )?Project Gutenberg[^\n]*)\s*$"
)
ILLUSTRATION = re.compile(r"(?im)^[ \t]*\[Illustration[^\]]*\][ \t]*$")
# EPUB sections that aren't the book itself: they'd skew the score and show up as "hardest part"
NOT_THE_BOOK = re.compile(
    r"^(acknowledg|copyright|about the author|also by|other books by|contents|table of contents|"
    r"dedication|(?:words of )?praise\b|books by|title page|cover|index$|"
    r"(?:end)?notes$|(?:select(?:ed)? )?bibliography$|references$|works cited$|glossary$|"  # whole title only
    r"further reading$|chronology$|a note on the (?:text|translation)$|picture acknowledg|"
    r"(?:[A-Z] ){10}|"  # the A-Z letter run that opens many indexes
    r"شكر|المحتويات|الفهرس|حقوق|عن المؤلف|الإهداء|المراجع$|الهوامش$)",
    re.IGNORECASE)
STORY_EDGE = re.compile(r"^\s*(prologue|epilogue|introduction|preface|conclusion|afterword|مقدمة|تمهيد|خاتمة)\b",
                        re.IGNORECASE)
NUMBERED = re.compile(r"^\d{1,3}\.? \S")  # "1 The Beginning", "2. The Middle"
MOBI_TITLE_PAGE_WORDS = 100  # a Kindle section this short is a title page, not text
TOC_MAX_WORDS = 1000      # a repeated heading with less text under it is a contents line
MIN_CHAPTER_WORDS = 300   # smaller pieces (title pages, short notes) join the next chapter
_NUMBER_WORD = (r"(?:one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|thirteen|fourteen|fifteen|"
                r"sixteen|seventeen|eighteen|nineteen|twenty|thirty|forty|fifty|sixty|seventy|eighty|ninety|"
                r"hundred|first|second|third|fourth|fifth|sixth|seventh|eighth|ninth|tenth|eleventh|twelfth|last)")
# a short line that starts with a chapter word and a number: "Chapter 3", "CHAPTER IV. The Storm",
# "Part Twenty-One", "الفصل الثالث"
HEADING = re.compile(
    rf"^[ \t]*(?P<label>(?:chapter|book|part|letter|section|canto|act)[ \t]+"
    rf"(?:[0-9]+|[ivxlcdm]+(?![a-z])|{_NUMBER_WORD}(?:-{_NUMBER_WORD})?)\b"
    r"|(?:الفصل|الباب|الجزء|المقالة|القسم)[ \t]+\S+)[^\n]{0,60}$",
    re.IGNORECASE | re.MULTILINE,
)


def _clean_txt(text: str) -> str:
    """Drop the Project Gutenberg header and licence (around the START / END marker lines) and illustration
    placeholders. The licence is ~3,000 words, longer than a picture book, so its position says nothing."""
    start = PG_START.search(text)
    if start:
        text = text[start.end():]
    end = PG_END.search(text)
    if end:
        text = text[:end.start()]
    return ILLUSTRATION.sub("", text)


def read_chapters(path: Path) -> list[tuple[str, str]]:
    """(title, text) per chapter, in reading order."""
    ext = path.suffix.lower()
    if ext == ".epub":
        parts = _epub_parts(path)
    elif ext == ".txt":
        parts = _split_headings(_clean_txt(path.read_text(encoding="utf-8", errors="ignore")))
    elif ext in (".mobi", ".azw", ".azw3"):
        parts = _mobi_parts(path)
    elif ext == ".pdf":
        from pypdf import PdfReader
        parts = _split_headings("\n".join(p.extract_text() or "" for p in PdfReader(path).pages))
    else:
        raise ValueError(f"unsupported file type {ext!r}; use one of {', '.join(SUPPORTED)}")
    # NFKC turns Arabic presentation forms (common in PDFs) back into plain letters
    return _merge_small([(t, unicodedata.normalize("NFKC", x)) for t, x in parts])


def _split_headings(text: str) -> list[tuple[str, str]]:
    marks = list(HEADING.finditer(text))
    # A table of contents is a run of headings that all repeat later in the book, each with less text
    # under it than a real chapter (contents can list chapter names under each part); its last line can
    # have the front matter under it, so the whole run goes. A repeated heading with a chapter's worth
    # of text is kept: some books restart "Chapter 1" in each part.
    def key(m):  # "PART ONE" in the contents and "PART ONE--The Old Buccaneer" in the text match
        return " ".join(m.group("label").lower().split()).rstrip(".")
    last = {key(m): i for i, m in enumerate(marks)}
    repeats = [last[key(m)] != i for i, m in enumerate(marks)]
    short = [i + 1 < len(marks) and len(text[m.end(): marks[i + 1].start()].split()) < TOC_MAX_WORDS
             for i, m in enumerate(marks)]
    toc = [False] * len(marks)
    for i in range(len(marks)):
        toc[i] = repeats[i] and (short[i] or (i > 0 and toc[i - 1]))
    marks = [m for m, t in zip(marks, toc) if not t]
    if len(marks) < 3:  # no real chapter structure; the scorer falls back to fixed-size parts
        return [("", text)]
    parts = [("Opening", text[: marks[0].start()])]
    for m, nxt in zip(marks, marks[1:] + [None]):
        parts.append((" ".join(m.group(0).split()), text[m.end(): nxt.start() if nxt else len(text)]))
    return parts


def _merge_small(parts: list[tuple[str, str]]) -> list[tuple[str, str]]:
    out, carry = [], ""
    for title, text in parts:
        text = carry + "\n\n" + text if carry else text
        if len(text.split()) < MIN_CHAPTER_WORDS:
            carry = text
            continue
        out.append((title, text))
        carry = ""
    if carry:
        if out:
            out[-1] = (out[-1][0], out[-1][1] + "\n\n" + carry)
        else:
            out.append(("", carry))
    return out


def _epub_parts(path: Path) -> list[tuple[str, str]]:
    with zipfile.ZipFile(path) as z:
        names = z.namelist()
        container = z.read("META-INF/container.xml").decode("utf-8", "ignore")
        opf_path = re.search(r'full-path="([^"]+)"', container).group(1)
        opf = z.read(opf_path).decode("utf-8", "ignore")
        manifest = {}
        for item in re.findall(r"<item\b[^>]*>", opf):
            id_, href = re.search(r'\bid="([^"]+)"', item), re.search(r'\bhref="([^"]+)"', item)
            if id_ and href:
                manifest[id_.group(1)] = posixpath.normpath(posixpath.join(posixpath.dirname(opf_path), href.group(1)))
        order = [manifest[i] for i in re.findall(r'<itemref\b[^>]*\bidref="([^"]+)"', opf) if i in manifest]
        order = [n for n in order if n in names] or sorted(n for n in names if n.endswith((".xhtml", ".html", ".htm")))
        toc = _epub_toc(z, names, opf, opf_path, manifest)
        parts, current = [], ""
        for i, name in enumerate(order, 1):
            page = z.read(name).decode("utf-8", "ignore")
            page = re.sub(r"(?is)<(script|style|head)\b.*?</\1>", " ", page)
            # The table of contents says where each section starts: a file, often an anchor inside it
            # (EPUBs are frequently split by page count, so a chapter can begin mid-file). Text before
            # a file's first marker continues the section before. Headings can be images, so a page's
            # own heading is only the fallback when the book has no table of contents.
            marks = sorted((_anchor_pos(page, frag), label) for frag, label in toc.get(name, []))
            if not toc:
                heading = re.search(r"(?is)<h[1-3]\b[^>]*>(.*?)</h[1-3]>", page)
                current = " ".join(html.unescape(re.sub(r"<[^>]+>", " ", heading.group(1))).split()) if heading else ""
            cuts = [(0, current)] + marks
            for (start, title), nxt in zip(cuts, cuts[1:] + [(len(page), None)]):
                current = title
                _add_part(parts, title, page[start:nxt[0]], i)
    return _keep_story(parts)


def _keep_story(parts: list[tuple[str, str]]) -> list[tuple[str, str]]:
    """With real chapter titles, the book runs from the first to the last of them; what's outside
    (reading-group guides, excerpts of the next book, author notes) isn't the story."""
    story = [i for i, (t, _) in enumerate(parts) if HEADING.match(t) or STORY_EDGE.match(t) or NUMBERED.match(t)]
    return parts[story[0]: story[-1] + 1] if len(story) >= 3 else parts


def _mobi_parts(path: Path) -> list[tuple[str, str]]:
    """Kindle files: unpacked to an EPUB (newer files) or one HTML file with page breaks (older ones)."""
    import shutil

    import mobi
    try:
        tmp, out = mobi.extract(str(path))
    except Exception as e:  # DRM-protected or damaged files
        raise ValueError(f"can't unpack {path.name} (DRM-protected?): {e}") from e
    try:
        if out.endswith(".epub"):
            return _epub_parts(Path(out))
        page = Path(out).read_text(encoding="utf-8", errors="ignore")
        page = re.sub(r"(?is)<(script|style|head)\b.*?</\1>", " ", page)
        parts, title_page = [], ""
        for chunk in re.split(r"(?i)<mbp:pagebreak\s*/?>", page):
            text = html.unescape(re.sub(r"<[^>]+>", " ", re.sub(r"(?i)</(p|div|h[1-6]|li)\s*>|<br\s*/?>", "\n\n", chunk)))
            lines = [" ".join(line.split()) for line in text.split("\n") if line.strip()]
            if not lines:
                continue
            # a section opens with its title; a bare chapter number goes with the line after it ("1" / "The Beginning")
            title = f"{lines[0]} {lines[1]}" if len(lines) > 1 and re.fullmatch(r"\d{1,3}", lines[0]) else lines[0]
            if len(text.split()) < MOBI_TITLE_PAGE_WORDS:  # a chapter's title page: its title names the next section
                title_page = title
                continue
            if title_page and not (NUMBERED.match(title) or HEADING.match(title)):
                title = title_page  # a numbered or "Chapter" title of its own wins over a part divider
            title_page = ""
            if not NOT_THE_BOOK.match(title):
                parts.append((title[:80], text))
        return _keep_story(parts)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def _add_part(parts: list, title: str, chunk: str, i: int) -> None:
    if NOT_THE_BOOK.match(title):
        return
    chunk = re.sub(r"(?i)</(p|div|h[1-6]|li)\s*>|<br\s*/?>", "\n\n", chunk)
    text = html.unescape(re.sub(r"<[^>]+>", " ", chunk))
    if not text.split():
        return
    if parts and title and parts[-1][0] == title:  # one section spread over several files
        parts[-1] = (title, parts[-1][1] + "\n\n" + text)
    else:
        # untitled sections are not called "Part N": that would read as a chapter heading
        parts.append((title[:80] or f"Untitled part {i}", text))


def _anchor_pos(page: str, fragment: str) -> int:
    """Where the element with this id starts; 0 for no fragment or an id that isn't there."""
    if not fragment:
        return 0
    m = re.search(r"""\bid=["']""" + re.escape(fragment) + r"""["']""", page)
    return page.rfind("<", 0, m.start()) if m else 0


def _epub_toc(z, names, opf, opf_path, manifest) -> dict[str, list[tuple[str, str]]]:
    """File -> [(anchor id or "", section title)], from the EPUB 2 toc.ncx or the EPUB 3 nav document."""
    def resolve(base, href):
        path, _, frag = html.unescape(href).partition("#")
        return posixpath.normpath(posixpath.join(posixpath.dirname(base), path)), frag
    ncx_id = re.search(r'<spine\b[^>]*\btoc="([^"]+)"', opf)
    ncx = manifest.get(ncx_id.group(1)) if ncx_id else next((n for n in names if n.endswith(".ncx")), None)
    entries = []
    if ncx and ncx in names:
        doc = z.read(ncx).decode("utf-8", "ignore")
        for label, src in re.findall(r"(?s)<navLabel>\s*<text>(.*?)</text>.*?<content\b[^>]*\bsrc=\"([^\"]+)\"", doc):
            entries.append((resolve(ncx, src), label))
    else:
        nav = re.search(r'<item\b[^>]*\bproperties="[^"]*\bnav\b[^"]*"[^>]*>', opf)
        href = re.search(r'\bhref="([^"]+)"', nav.group(0)) if nav else None
        if href:
            nav_path, _ = resolve(opf_path, href.group(1))
            doc = z.read(nav_path).decode("utf-8", "ignore") if nav_path in names else ""
            toc_block = re.search(r'(?s)<nav\b[^>]*toc[^>]*>(.*?)</nav>', doc)
            links = re.findall(r'(?s)<a\b[^>]*\bhref="([^"]+)"[^>]*>(.*?)</a>', toc_block.group(1) if toc_block else doc)
            entries += [(resolve(nav_path, src), label) for src, label in links]
    toc = {}
    for (path, frag), label in entries:
        label = " ".join(html.unescape(re.sub(r"<[^>]+>", " ", label)).split())
        if label and (frag, label[:80]) not in toc.get(path, []):
            toc.setdefault(path, []).append((frag, label[:80]))
    return toc


def detect_language(text: str) -> str:
    sample = text[:200_000]
    arabic = sum(1 for c in sample if "؀" <= c <= "ۿ")
    latin = sum(1 for c in sample if c.isascii() and c.isalpha())
    return "ar" if arabic > latin else "en"
