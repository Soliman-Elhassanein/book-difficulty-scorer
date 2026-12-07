# Book Difficulty Scorer

Score English and Arabic books by how hard they are to read, and find the ones just above your level.

You tell it how hard the books you finish felt. It scores any new book on several separate dimensions of difficulty, works out your level from your ratings, and points you to books 5–15 points above it, so you keep pushing yourself forward without hitting a wall.

For example, for a reader who rated *The Trial* 50 ("just right"):

```text
$ uv run books check "data/books/The Picture of Dorian Gray - Oscar Wilde.txt"

The Picture of Dorian Gray - Oscar Wilde — English, 79,562 words
  Book difficulty: 48/100    Your level (English): 45
  Verdict: COMFORTABLE; should feel about 53/100 (1 rating)
  Words you likely know: 95.8%  (98%+ is comfortable; you know roughly 14,355 words)
  Needs about 11,802 known words to cover 95% of it, 28,076 for 98%
  Vocabulary     ███░░░░░░░   32
  Word load      █████░░░░░   52  ← biggest factor: abstract or late-learned words
  Syntax         ██░░░░░░░░   24
  Variety        ████░░░░░░   39
  Cohesion       ████████░░   78
  Predictability ██████░░░░   63
  Readability    █████░░░░░   46
  Length         ████████░░   76
  Hardest part: CHAPTER XI. (64/100); easiest: CHAPTER XX. (38)
```

## What it does

- **Scores difficulty on separate dimensions**, so you see *why* a book is hard, not just one number:
  - vocabulary rarity, lexical variety, syntax, discourse cohesion, language-model predictability, and length
  - for **English**: word load (age of acquisition and abstractness) and CEFR sentence readability (`ReadABERT`)
  - for **Arabic**: morphology (clitics and broken plurals), unvoweled ambiguity (*tashkeel*), register (dialect and Classical-vs-MSA contrast), and 19-level readability (`BAREC`)
- **Works in English and Arabic**, with a separate scale and level for each language.
- **Learns your level** from books you rate (or a 5-minute yes/no vocabulary test). After 8 ratings in a language, a ridge-regularized personal model learns which kinds of difficulty matter most to you.
- **Points out the hardest and easiest chapter** of each book.
- **Reads `.epub`, `.mobi` / `.azw` / `.azw3` (DRM-free Kindle files), `.txt`, and `.pdf`.** Automatically skips tables of contents, notes, indexes, acknowledgments, and Project Gutenberg boilerplate.
- **Every dimension counts.** Each carries at least 5% of the score, while neural readability is capped at 30% so interpretable linguistic dimensions keep at least 70%.
- **Calibrated and benchmarked on real data:** fitted on 4,724 English passages (CLEAR) and 1,922 Arabic documents (BAREC), and checked independently across parallel learner texts, CEFR exams, school grades, and classical study ladders.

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

Each book gets a 0–100 score on each dimension, where higher means harder. The dimensions are combined with fitted weights into one difficulty score.

| Dimension | What it measures | Language |
|---|---|---|
| Vocabulary | **EN:** content-word Zipf rarity, 3+ syllable share, and low-prevalence hard-word share (`n95`/`n98` coverage still estimates known words). **AR:** unrounded content-word SAMER level (1–5) and hard/OOV share | both |
| Word load | Kuperman age of acquisition (mean and 90th percentile) and Brysbaert abstractness (reverse concreteness) | English |
| Syntax | Words per sentence (mean and 90th percentile), parse-tree depth, plus English noun modifiers per noun and passive sentence rate | both |
| Variety | MTLD, a measure of lexical variety that doesn't depend on text length | both |
| Cohesion | Jaccard content-word overlap between neighbouring sentences, and linking words ("because", "therefore") per 100 words | both |
| Predictability | How surprised a causal language model (`pythia-410m` / `aragpt2-base`) is per word (with `PERSON` names normalized) | both |
| Morphology | Attached clitics per word and broken plurals | Arabic |
| Tashkeel | Unvoweled content words with context ambiguity or no dictionary analysis | Arabic |
| Register | Max of dialect share and Classical-vs-MSA corpus log-likelihood contrast | Arabic |
| Readability | Sampled sentence readability from a capped neural model (`readabert-en` CEFR 1–6 or `readability-arabertv2-d3tok-reg` 1–19) | both |
| Length | Total words (small fixed 0.05 weight) | both |

**Fitted weights & held-out accuracy:**

| Language | Fitted weights | Held-out accuracy |
|---|---|---|
| English (v7) | word load 0.23, readability 0.19, predictability 0.18, syntax 0.17, vocabulary 0.14, variety 0.05, cohesion 0.05 | **`r = 0.76`, `ρ = 0.78`** on CLEAR (`n = 989`, `Info − Lit` bias `+0.05 SD`, `0` conflicts; `r = 0.75` without neural). Beats CAREC (`0.61`), New Dale–Chall (`0.59`), SMOG (`0.59`), and Flesch–Kincaid (`0.53`). |
| Arabic (v8) | readability 0.30, syntax 0.27, vocabulary 0.13, and 0.05 each for variety, cohesion, predictability, morphology, tashkeel, register | **`r = 0.90`, `ρ = 0.90`** on clean prose BAREC (`n = 135`; `r = 0.68`, `ρ = 0.67` on all 193 BAREC test documents). |

Every fitted dimension carries at least 0.05; Length adds a fixed 0.05.

**Benchmarks (Spearman `ρ` / pairs in order):**

- **English v7 (`benchmark_en`):** OneStopEnglish within-article `0.98` / `99%` (across all 567 articles `0.73` / `86%`), Cambridge Exams A2–C2 `0.88` / `91%`, UniversalCEFR ELG `0.86` / `88%`, held-out CLEAR `0.78` / `79%`, 32 well-known books in 4 tiers (picture books to *Paradise Lost*) `0.76` / `85%`, McGuffey reader ladder `0.96` / `95%`, same-content pairs (children's retellings and old verse vs modern prose translations) `91%` (19 of 21 certain pairs, mean gap 10.7 points).
- **Arabic v8 (`benchmark`):** Emarati textbooks `0.82` / `85%`, Saudi DARES `0.86` / `86%`, whole Hindawi books `0.85` / `83%`, adult-learner GLOSS `0.63` / `75%`, classical OpenITI ladders `0.13` / `57%`.

Full tables and breakdowns are in [doc/calibration.md](doc/calibration.md), and the underlying research is in [doc/research/difficulty-dimensions.md](doc/research/difficulty-dimensions.md).

## How it finds your level

- **Your level** is the book score that would feel "just right" (50) to you. Each rating gives one estimate: *book score + 50 − your rating*. Newer ratings count more, so your level follows your progress.
- **After 8 ratings in a language**, a personal model learns how much each dimension matters to you. For example, it can learn whether long sentences bother you more than rare or abstract words.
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
| [doc/example-scores.md](doc/example-scores.md) | Scores for 100 Project Gutenberg classics (English v6) and *Kalila wa Dimna* (Arabic v8) |
| [doc/how-it-works.md](doc/how-it-works.md) | How the code works: pipeline, modules, data caches, and how to extend it |
| [doc/calibration.md](doc/calibration.md) | Calibration details, held-out metrics, English & Arabic benchmarks, and corpus quirks |
| [doc/research/difficulty-dimensions.md](doc/research/difficulty-dimensions.md) | Research on what makes text hard, with references |
| [doc/research/raw/](doc/research/raw/) | Source reports across academic literature, GitHub tools, and corpora |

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
  score.py                  measures -> 0-100 dimensions -> book & chapter scores
  reader.py                 reader level, personal weights, coverage & verdicts
  store.py                  all scored books in one SQLite file (books + sections tables)
  vocabtest.py              yes/no vocabulary test with guessing correction
  calibrate.py              fitting anchors, dimension weights, and neural blends
  benchmark_en.py           4-set English benchmark (OneStopEnglish, Cambridge, ELG, CLEAR)
  benchmark.py              6-set Arabic benchmark + 28 matn/sharh/mukhtasar pairs
  standard_ebooks.py        scores the Standard Ebooks catalogue into the same database
  catalogs.py               genres and reader ratings from Gutenberg, Standard Ebooks, Goodreads, Open Library
  levels.py                 estimated Lexile and ATOS levels (fitted to published values; levels.json)
  lexile_benchmark.py       our scores vs published Lexile and ATOS for ~420 books
  classical_benchmark.json  classical Arabic study ladders and same-content pairs
  weights.json              fitted anchors and dimension weights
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
uv run python -m book_difficulty.calibrate     # refit weights; downloads CLEAR and BAREC to data/calibration/
uv run python -m book_difficulty.benchmark_en  # English benchmark; downloads sets to data/benchmark/
uv run python -m book_difficulty.benchmark     # Arabic benchmark; downloads sets to data/benchmark/
uv run python -m book_difficulty.standard_ebooks run  # score the Standard Ebooks catalogue (data/standard-ebooks/)
uv run python -m book_difficulty.catalogs      # add genres and ratings to every scored book (downloads to data/catalogs/)
```

After a recalibration, `score.rescore()` updates scores in seconds from saved raw measures whenever scoring version hasn't changed; bumping `score.VERSION[lang]` automatically re-analyzes saved books on next run.

## Limits

- **Scores sort books into broad bands; small gaps don't mean much.** Books within a few points of each other often feel similar.
- **Native-schooling calibration.** CLEAR and BAREC come largely from school reading and annotated curricula rather than pleasure reading or non-native learners. Rating 8+ finished books adapts dimension weights via the personal model.
- **English and Arabic sit on separate scales**, so the tool tracks one level per language.
- **Arabic corpus quirks.** Because BAREC mixes sources (highly voweled scripture, children's songs, news), `predictability`, `tashkeel`, `register`, `overlap`, and `conn` keep their research directions at the `0.05` floor. Classical study ladders (`ρ = +0.13`) measure assumed subject knowledge alongside reading difficulty, and `araeye` readers' ratings remain uncorrelated (`ρ = −0.07`).
- **PDFs need a text layer**, and scanned or complex-layout Arabic PDFs extract poorly; prefer EPUB or UTF-8 TXT. Kindle files must be DRM-free.

## Data and licences

- **CLEAR corpus** (Crossley et al., 2023): CC BY-NC-SA 4.0
- **BAREC corpus** (Elmadani, Habash & Taha-Thomure, 2025): CC BY-SA 4.0
- **English psycholinguistic lexicons:** Brysbaert concreteness (2014), Brysbaert word prevalence (2019), Kuperman AoA (2012) — non-commercial research use
- **Neural readability models:** `tareknaous/readabert-en` (Apache-2.0), `CAMeL-Lab/readability-arabertv2-d3tok-reg` (MIT)
- **Arabic lexicons & frequency lists:** SAMER Readability Lexicon (MIT repo / NYU research-only), CAMeL CA & MSA Frequency Lists v1.0 (CC BY-SA 4.0)
- **Genres and ratings:** Project Gutenberg catalogue (public domain), Standard Ebooks subjects (public domain), goodbooks-10k (CC BY-SA 4.0), Open Library search API
- **Benchmarks:** OneStopEnglish (CC BY-SA 4.0), UniversalCEFR (Cambridge Exams / ELG — per source licences), DARES 2.0, Khallaf & Sharoff GLOSS, AraEyebility, Hindawi E-Book Corpus, OpenITI

Only the fitted numbers in `book_difficulty/weights.json` are stored in git. Books and downloaded corpora and lexicons stay in `data/`, everything computed from them (including the scored-book database `results/library.db`) in `results/`, and your ratings and test results in `personal/`; none of these folders are in git.
