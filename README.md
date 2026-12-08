# Book Difficulty Scorer

Score English and Arabic books by how hard they are to read, and find the ones just above your level.

You tell it how hard the books you finish felt. It scores any new book on many separate measures of difficulty, works out your level from your ratings, and points you to books 5–15 points above it, so you keep pushing yourself forward without hitting a wall.

For example, before any book has been rated:

```text
$ uv run books check "data/books/The Picture of Dorian Gray - Oscar Wilde.txt"

The Picture of Dorian Gray - Oscar Wilde — English, 79,562 words
  Book difficulty: 65/100
  Your level: unknown. Rate a finished English book (books finished FILE RATING) or take the test (books test en).
  Needs about 11,802 known words to cover 95% of it, 28,076 for 98%
  Estimated Lexile ~866L, ATOS ~7.3  (our estimates in those systems' units, not official measures)
  Vocabulary
    rare content words                      █████░░░░░   51
    long words (3+ syllables)               ██░░░░░░░░   23
    words many adults don't know            ██░░░░░░░░   24
  Word load
    words learned late (average)            ████░░░░░░   41
    a layer of very late-learned words      ██████░░░░   58
    abstract words                          ██████░░░░   58
  Syntax
    long sentences (average)                █░░░░░░░░░   14
    a layer of very long sentences          ███░░░░░░░   31
    deeply nested sentences                 ██░░░░░░░░   18
    heavily modified nouns                  █████░░░░░   46
    passive voice                           █░░░░░░░░░    8
  Readability
    sentence level (neural model, average)  ███░░░░░░░   26
    the hardest sentences (neural model)    ███████░░░   67
  Predictability
    unpredictable phrasing                  █████░░░░░   52
  Variety
    many different words                    ████░░░░░░   39
  Cohesion
    little word overlap between sentences   █████████░   88
    few linking words                       ███████░░░   68
  Length
    long book                               ████████░░   76  ← biggest factor
  Hardest part: CHAPTER XI. (85/100); easiest: CHAPTER XIII. (42)
```

Once you rate books you've finished, it also shows your level, a verdict ("comfortable", "slightly harder: a good stretch", …) and the share of the book's words you likely know.

## What it does

- **Scores difficulty on separate measures**, so you see *why* a book is hard, not just one number:
  - for **English**: 17 measures plus length, each scored 0–100 and weighted on its own: word rarity, long words, little-known words, age of acquisition, abstractness, sentence length and structure, passives, CEFR sentence readability (`ReadABERT`), language-model surprise (`pythia-410m`), lexical variety and cohesion
  - for **Arabic**: dimensions for vocabulary, syntax, variety, cohesion, predictability, morphology (clitics and broken plurals), unvoweled ambiguity (*tashkeel*), register (dialect and Classical-vs-MSA contrast), 19-level readability (`BAREC`) and length
- **Works in English and Arabic**, with a separate scale and level for each language.
- **Learns your level** from books you rate (or a 5-minute yes/no vocabulary test). After 8 ratings in a language, a ridge-regularized personal model learns which kinds of difficulty matter most to you.
- **Points out the hardest and easiest chapter** of each book.
- **Reads `.epub`, `.mobi` / `.azw` / `.azw3` (DRM-free Kindle files), `.txt`, and `.pdf`.** Automatically skips tables of contents, notes, indexes, acknowledgments, and Project Gutenberg boilerplate.
- **Every measure counts.** In English each of the 18 components carries at least 2% of the score and length at most 15%; in Arabic each dimension carries at least 5% and neural readability at most 30%.
- **Trained and tested on real data.** English: **6,913 labelled texts from 7 datasets** (CLEAR, ELG, OneStopEnglish, Cambridge exams, Amazon grade ranges, hand-labelled book tiers, McGuffey readers) plus 35 harder/easier book pairs, each dataset with its own learned conversion to the 0–100 scale and its own train/validation/test split ([doc/training.md](doc/training.md)). Arabic: 1,922 BAREC documents. Both are checked on independent benchmarks.
- **Checked against Lexile and ATOS**, never trained on them: published values for 1,281 books (from Amazon, Libby/OverDrive, Open Library, and publisher and school lists), and an **estimated Lexile and ATOS** for every English book ([doc/external-benchmark.md](doc/external-benchmark.md)).

## Install

You need [uv](https://docs.astral.sh/uv/). It installs Python 3.12 for you (and pulls the CUDA PyTorch build on Linux for GPU acceleration, or CPU elsewhere).

```sh
git clone https://github.com/Soliman-Elhassanein/book-difficulty-scorer.git
cd book-difficulty-scorer
uv sync                        # Python 3.12 and dependencies
uv run camel_data -i light     # Arabic morphology and dialect data (about 500 MB, once)
```

These download automatically to Hugging Face / `data/lexicons/` the first time they're needed:

- **English:** `EleutherAI/pythia-410m`, `tareknaous/readabert-en`, Brysbaert concreteness/prevalence norms, Kuperman age-of-acquisition ratings
- **Arabic:** `aubmindlab/aragpt2-base`, `CAMeL-Lab/readability-arabertv2-d3tok-reg`, Stanza's Arabic parser, SAMER readability lexicon, and CAMeL Classical/MSA frequency tables

## Quick start

1. **Put books in `data/books/`**: `.epub`, `.mobi`, `.azw`, `.azw3`, `.txt`, or `.pdf`. The folder is gitignored.
2. **Set your level.** Rate a book you've finished, where 50 means "just right, some effort":

   ```sh
   uv run books finished "data/books/Some Book You Read.epub" 50
   ```

   No book to rate yet? Take the 5-minute vocabulary test instead: `uv run books test en` (or `ar`).
3. **Find your next book:**

   ```sh
   uv run books next
   ```

   Books marked `→` are your stretch books.

Keep rating books as you finish them, and your level moves up with you.

## Commands

| Command | What it does |
|---|---|
| `books finished FILE RATING` | Rate a finished book, 0–100 (50 = just right). Sets or updates your level. |
| `books check FILE` | Score one book and compare it to your level. |
| `books next [FOLDER]` | Score every book in a folder (default `data/books/`) and rank them for you. |
| `books level` | Show your level, vocabulary estimate, and rated books, per language. |
| `books test en\|ar` | Yes/no vocabulary test that gives a starting level. |

Run each one as `uv run books …`. First-time scoring of a full novel takes from a few seconds to about a minute depending on length and GPU availability; after that it is cached, so rescoring is instant.

## How it scores

**English (calibration v8).** Each of 17 measures, plus length, becomes a 0–100 component. Its two anchors are the 1st and 99th percentile on CLEAR passages, with the direction fixed by the research. The book score is the weighted average of the components, stretched so that the easiest 1% of all known texts sit at 2 and the hardest 1% at 98.

| Heading | Components (weight) |
|---|---|
| Word load | late-learned words, 90th pct. `aoa_p90` (0.134) · abstract words `abstract` (0.111) · average age of acquisition `aoa` (0.02) |
| Predictability | language-model surprise per word `bits` (0.126) |
| Variety | lexical variety `mtld` (0.101) |
| Readability | hardest sentences by ReadABERT `readabert_p90` (0.099) · average sentence CEFR level `readabert` (0.051) |
| Syntax | longest sentences `sent_len_p90` (0.028) · average sentence length, parse depth, noun modifiers, passives (0.02 each) |
| Vocabulary | content-word rarity, 3+ syllable words, little-known words (0.02 each) |
| Cohesion | word overlap between sentences, linking words (0.02 each, reversed) |
| Length | total words, log scale (0.15, the cap) |

The weights are trained on all labelled datasets at once ([doc/training.md](doc/training.md)). **Held-out test results** (Spearman ρ on each dataset's untouched 20%):

| Test set | v7 (8 dimensions, CLEAR only) | **v8 (now)** |
|---|---:|---:|
| CLEAR passages (989) | 0.782 | 0.758 |
| ELG CEFR (142) | 0.853 | 0.851 |
| OneStopEnglish (114) | 0.719 | 0.726 |
| Cambridge exams (66) | 0.882 | 0.892 |
| Amazon grade, whole books (108) | 0.305 | 0.379 |
| Book tiers (6) | 0.794 | 0.896 |
| Lexile, 937 books: RMSE after a 2-number conversion | 199L | 199L |
| ATOS, 335 books: RMSE after a 2-number conversion | 1.65 | 1.56 |

On whole books, the mean score climbs through the four hand-labelled tiers: picture books 34, children's books 49, ordinary adult novels 65, famously hard 90.

**Arabic (v8).**

| Dimension | What it measures |
|---|---|
| Vocabulary | unrounded content-word SAMER level (1–5) and hard/OOV share |
| Syntax | words per sentence (mean and 90th percentile), parse-tree depth |
| Variety | MTLD |
| Cohesion | Jaccard content-word overlap between neighbouring sentences, linking words per 100 words |
| Predictability | surprise per word under `aragpt2-base` |
| Morphology | attached clitics per word and broken plurals |
| Tashkeel | unvoweled content words with context ambiguity or no dictionary analysis |
| Register | max of dialect share and Classical-vs-MSA log-likelihood contrast |
| Readability | sampled sentence readability (`readability-arabertv2-d3tok-reg`, 19 levels), capped at 30% |
| Length | total words (fixed 0.05) |

Fitted weights: readability 0.30, syntax 0.27, vocabulary 0.13, and 0.05 each for the other six. **Held-out:** `r = 0.90`, `ρ = 0.90` on clean-prose BAREC (`n = 135`; `ρ = 0.67` on all 193 test documents).

**Arabic benchmarks (Spearman `ρ` / pairs in order):** Emarati textbooks `0.82` / `85%`, Saudi DARES `0.86` / `86%`, whole Hindawi books `0.85` / `83%`, adult-learner GLOSS `0.63` / `75%`, classical OpenITI ladders `0.13` / `57%`.

Full details: [doc/training.md](doc/training.md) (English), [doc/calibration.md](doc/calibration.md) (anchors, Arabic, benchmark history) and [doc/research/difficulty-dimensions.md](doc/research/difficulty-dimensions.md) (why each measure).

## How it finds your level

- **Your level** is the book score that would feel "just right" (50) to you. Each rating gives one estimate: *book score + 50 − your rating*. Newer ratings count more, so your level follows your progress.
- **After 8 ratings in a language**, a personal model learns how much each component (English) or dimension (Arabic) matters to you. For example, it can learn whether long sentences bother you more than rare or abstract words.
- **The vocabulary test** counts as one extra rating, so you have a starting level from day one.

| How it should feel, minus 50 | Verdict |
|---|---|
| under −15 | too easy |
| −15 to −5 | easy |
| −5 to +5 | comfortable |
| **+5 to +15** | **slightly harder: a good stretch** |
| over +15 | too hard for now |

## Documentation

| Document | What's in it |
|---|---|
| [doc/training.md](doc/training.md) | **How the English score is trained**: the model, the 18 components, the 7 datasets, how labels are mapped onto one scale, splits, fitting, weights, the 0–100 stretch, results and limits |
| [doc/data.md](doc/data.md) | **Every dataset**: source, licence, size, how to get it, where it's stored, which code reads it; coverage analysis of labelled books |
| [doc/external-benchmark.md](doc/external-benchmark.md) | Published Lexile and ATOS values: collection, cleaning, matching, results, and the Lexile/ATOS estimators |
| [doc/how-it-works.md](doc/how-it-works.md) | How the code works: pipeline, modules, the database schema, and how to extend it |
| [doc/calibration.md](doc/calibration.md) | Anchors, the Arabic calibration, the English v5–v7 history, and the English and Arabic benchmarks |
| [doc/example-scores.md](doc/example-scores.md) | Scores for 100 Project Gutenberg classics (English v8) and *Kalila wa Dimna* (Arabic v8) |
| [doc/research/difficulty-dimensions.md](doc/research/difficulty-dimensions.md) | Research on what makes text hard, with references |
| [doc/research/raw/](doc/research/raw/) | Source reports across academic literature, GitHub tools, and corpora |
| [doc/research/lexile-sources/](doc/research/lexile-sources/) | Search reports: where published Lexile / ATOS values can be found, with counts and terms |

## Project layout

```text
book_difficulty/            the package
  cli.py                    the `books` command
  extract.py                epub, mobi/azw, txt (PG cleanup) and pdf -> chapters
  english.py                English analysis (spaCy, psycholinguistic norms, ReadABERT)
  arabic.py                 Arabic analysis (CAMeL Tools, Stanza, BAREC AraBERT)
  segment.py                Arabic punctuation-free sentence segmenter (ARASEG)
  predict.py                causal language-model surprise per word
  pipeline.py               chapters -> sentences for the detected language
  score.py                  measures -> 0-100 components (EN) / dimensions (AR) -> book & chapter scores
  reader.py                 reader level, personal weights, coverage & verdicts
  store.py                  all scored books in one SQLite file (books + sections tables)
  vocabtest.py              yes/no vocabulary test with guessing correction
  calibrate.py              anchors (both languages), Arabic weights, CLEAR-only English weights
  joint.py                  English weights trained on all labelled datasets at once (training.md)
  benchmark_en.py           8-set English benchmark (OneStopEnglish, Cambridge, ELG, CLEAR, books, McGuffey, pairs, ladders)
  benchmark.py              6-set Arabic benchmark + 28 matn/sharh/mukhtasar pairs
  standard_ebooks.py        scores the Standard Ebooks catalogue into the same database
  gutenberg.py              selects and scores the Project Gutenberg books that have a published level
  catalogs.py               genres and reader ratings from Gutenberg, Standard Ebooks, Goodreads, Open Library
  amazon_levels.py          Lexile / grade / reading age extract from Amazon Reviews 2023 book metadata
  libby.py                  Lexile / ATOS extract from the Libby (OverDrive) catalogue dump
  lexile_benchmark.py       our scores vs published Lexile, ATOS and grade ranges (1,281 books)
  levels.py                 estimated Lexile and ATOS levels (fitted to published values; levels.json)
  classical_benchmark.json  classical Arabic study ladders and same-content pairs
  weights.json              fitted anchors, weights, stretch and training report
  levels.json               Lexile / ATOS estimator coefficients
tests/                      pytest suite (53 tests)
doc/                        documentation and research
data/                       raw inputs: books (data/books/), lexicons, downloaded corpora (gitignored)
results/                    computed: library.db, cached measures, benchmark reports (gitignored)
personal/                   your ratings and test results; its own git repo (gitignored)
```

## Development

```sh
uv run pytest                                  # 53 tests
uvx ruff check book_difficulty tests           # lint
uv run python -m book_difficulty.calibrate     # anchors + Arabic weights; downloads CLEAR and BAREC
uv run python -m book_difficulty.joint         # train the English weights on all labelled data, rescore books
uv run python -m book_difficulty.benchmark_en  # English benchmark; downloads sets to data/benchmark/
uv run python -m book_difficulty.benchmark     # Arabic benchmark; downloads sets to data/benchmark/
uv run python -m book_difficulty.standard_ebooks run  # score the Standard Ebooks catalogue (data/standard-ebooks/)
uv run python -m book_difficulty.gutenberg select && uv run python -m book_difficulty.gutenberg run
uv run python -m book_difficulty.catalogs      # add genres and ratings to every scored book (downloads to data/catalogs/)
uv run python -m book_difficulty.lexile_benchmark  # compare with published Lexile / ATOS
uv run python -m book_difficulty.levels        # refit the Lexile / ATOS estimators (then: levels backfill)
```

The full order to rebuild the English training from scratch, and the data each step needs, are in [doc/training.md § 12](doc/training.md#12-reproducing-it) and [doc/data.md](doc/data.md).

After a recalibration, `score.rescore()` updates scores in seconds from saved raw measures whenever the scoring version hasn't changed. Bumping `score.VERSION[lang]` automatically re-analyzes saved books on the next run.

## Limits

- **Scores sort books into broad bands; small gaps don't mean much.** Books within a few points of each other often feel similar.
- **Native-schooling calibration.** Most labelled data comes from school reading, learner exams and annotated curricula rather than pleasure reading. Rating 8+ finished books adapts the weights via the personal model.
- **Few labelled whole books.** Of the 6,913 English training texts, 580 are whole books, and 541 of those are Amazon's noisy grade ranges. Length's weight (capped at 15%) rests mostly on them ([doc/training.md § 10](doc/training.md#10-known-limitations)).
- **Content-driven difficulty is invisible.** The score measures words and sentences, so books that are hard for their ideas or storytelling (Hemingway, Faulkner) can score low.
- **English and Arabic sit on separate scales**, so the tool tracks one level per language.
- **Arabic corpus quirks.** Because BAREC mixes sources (highly voweled scripture, children's songs, news), `predictability`, `tashkeel`, `register`, `overlap`, and `conn` keep their research directions at the `0.05` floor. Classical study ladders (`ρ = +0.13`) measure assumed subject knowledge alongside reading difficulty, and `araeye` readers' ratings remain uncorrelated (`ρ = −0.07`).
- **PDFs need a text layer**, and scanned or complex-layout Arabic PDFs extract poorly; prefer EPUB or UTF-8 TXT. Kindle files must be DRM-free.

## Data and licences

Every dataset, with source, licence and how to get it, is listed in [doc/data.md](doc/data.md). In short:

- **CLEAR corpus** (Crossley et al., 2023): CC BY-NC-SA 4.0
- **BAREC corpus** (Elmadani, Habash & Taha-Thomure, 2025): CC BY-SA 4.0
- **English psycholinguistic lexicons:** Brysbaert concreteness (2014), Brysbaert word prevalence (2019), Kuperman AoA (2012), for non-commercial research use
- **Neural models:** `tareknaous/readabert-en` (Apache-2.0), `EleutherAI/pythia-410m` (Apache-2.0), `CAMeL-Lab/readability-arabertv2-d3tok-reg` (MIT)
- **Arabic lexicons & frequency lists:** SAMER Readability Lexicon (MIT repo / NYU research-only), CAMeL CA & MSA Frequency Lists v1.0 (CC BY-SA 4.0)
- **Training and benchmark sets:** OneStopEnglish (CC BY-SA 4.0), UniversalCEFR Cambridge Exams (CC BY-NC-SA 4.0) and ELG (CC BY-NC 4.0), DARES 2.0, Khallaf & Sharoff GLOSS, AraEyebility, Hindawi E-Book Corpus, OpenITI
- **Book texts:** Project Gutenberg (public domain in the US; `sedthh/gutenberg_english` packaging, MIT), Standard Ebooks (CC0)
- **Genres and ratings:** Project Gutenberg catalogue (public domain), Standard Ebooks subjects (CC0), goodbooks-10k (CC BY-SA 4.0), Open Library (CC0)
- **Published levels (evaluation only, never redistributed):** Amazon Reviews 2023 book metadata (McAuley Lab, research use), the Libby/OverDrive `libby_records` metadata dump, Open Library, and publisher and school lists. Lexile® is a trademark of MetaMetrics, and ATOS® of Renaissance Learning.

Only the fitted numbers in `book_difficulty/weights.json` and `book_difficulty/levels.json` are stored in git. Books and downloaded corpora and lexicons stay in `data/`, everything computed from them (including the scored-book database `results/library.db`) in `results/`, and your ratings and test results in `personal/`; none of these folders are in git.
