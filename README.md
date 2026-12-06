# Book level scoring

Tell it how hard the books you finish felt. It scores new books, English or Arabic, and points you to the ones just above your level, so you keep pushing forward.

## Use

```sh
uv run books finished "path/to/book.epub" 45   # finished it; it felt 45/100 hard (50 = just right)
uv run books check "path/to/next-book.pdf"     # score a book against your level
uv run books next                              # rank every book in books/ (or: books next FOLDER)
uv run books level                             # your level, vocabulary and rated books
uv run books test en                           # 5-minute vocabulary test: a starting level (en or ar)
uv run books report                            # write results/english-books.md and results/arabic-books.md
```

Files: `.txt`, `.epub`, `.pdf`. PDFs need a text layer, and Arabic PDFs often extract badly, so prefer EPUB or TXT. Scoring a novel takes one to a few minutes the first time; after that it's saved in `data/library.json`. Your ratings live in `data/ratings.json`, and test results in `data/tests.json`.

## First-time setup

```sh
uv sync                                   # Python 3.12 and the libraries (~1.5 GB with torch)
uv run camel_data -i light                # Arabic morphology and dialect data (~500 MB, once)
```

The language models (`distilgpt2`, `aubmindlab/aragpt2-base`) and Stanza's Arabic parser download themselves the first time they're needed.

## How it scores

Each book gets a 0–100 score per dimension, combined into one difficulty score. The research behind each dimension is in [doc/research/difficulty-dimensions.md](doc/research/difficulty-dimensions.md), and the fitting results are in [doc/calibration.md](doc/calibration.md).

| Dimension | Measures | Languages |
|---|---|---|
| Vocabulary | how many of the most common words you'd need to know 95% of the running words (lemmas, names removed) | both |
| Syntax | words per sentence; parse-tree depth (spaCy, Stanza) | both |
| Variety | MTLD, a length-stable measure of word variety | both |
| Cohesion | how often neighbouring sentences share content words; linking words per 100 words | both |
| Predictability | language-model surprise in bits per word, on a sample of passages | both |
| Morphology | clitics per word; broken plurals (CAMeL Tools) | Arabic |
| Tashkeel | unvoweled content words with more than one possible reading | Arabic |
| Register | share of text not in MSA (dialect ID on 5-sentence windows) | Arabic |
| Length | total words (fixed small weight) | both |

The weights, and the direction of each measure, are fitted on texts with known difficulty: CLEAR for English and BAREC for Arabic (`uv run python -m booklevel.calibrate`, written to `booklevel/weights.json`). A dimension the data gives no weight is still shown, marked "shown, not counted". Each book's raw measures are saved, so after a recalibration the library rescores in seconds instead of rerunning the language analysis.

Scored results, one table per language, are in [results/english-books.md](results/english-books.md) (102 books: 100 Gutenberg classics plus two EPUBs) and [results/arabic-books.md](results/arabic-books.md). Regenerate them with `uv run books report`. In the English list, the Bhagavad Gita is Edwin Arnold's translation, and Kafka's *The Castle* is missing because its English translation isn't public domain.

The report also names the hardest and easiest chapter. It finds chapters from EPUB structure or from "Chapter …" / "الفصل …" headings, and falls back to 3,000-word parts. Tables of contents are skipped. In EPUBs, sections come from the book's own table of contents, down to anchors inside files, and extras like acknowledgments, notes, indexes and reading-group guides are dropped.

## How it finds your level

- **Up to 7 ratings in a language:** each rating gives one estimate, book score + 50 − your rating. Your level is their average, with each older rating counting 0.8× the next newer one, so the level follows your growth.
- **8 or more ratings:** a personal model learns how much each dimension matters *to you*, for example whether long sentences bother you more than rare words. It starts from the calibrated weights and only moves as far as your ratings support.
- **Vocabulary test:** counts as one extra rating, so you have a level from day one. It fades as real ratings come in.
- **Words you know:** estimated from your ratings and the test. A book that felt 50 is assumed to be read at about 98% known-word coverage.

**Verdict:** how hard the book should feel to you, minus 50.

| Difference | Verdict |
|---|---|
| under −15 | too easy |
| −15 to −5 | easy |
| −5 to +5 | comfortable |
| **+5 to +15** | **slightly harder: a good stretch** |
| over +15 | too hard |

## Develop

```sh
uv run pytest                               # 32 tests
uv run python -m booklevel.calibrate        # refit weights (downloads CLEAR and BAREC to data/calibration/)
```
