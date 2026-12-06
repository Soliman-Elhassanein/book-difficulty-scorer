# Book Difficulty Scorer

Score English and Arabic books by how hard they are to read, and find the ones just above your level.

You tell it how hard the books you finish felt. It scores any new book on several separate dimensions of difficulty, works out your level from your ratings, and points you to books 5–15 points above it, so you keep pushing yourself forward without hitting a wall.

For example, for a reader who rated *The Trial* 50 ("just right"):

```text
$ uv run books check "books/The Picture of Dorian Gray - Oscar Wilde.txt"

The Picture of Dorian Gray - Oscar Wilde — English, 76,712 words
  Book difficulty: 42/100    Your level (English): 37
  Verdict: COMFORTABLE; should feel about 54/100 (1 rating)
  Words you likely know: 96.0%  (98%+ is comfortable; you know roughly 14,192 words)
  Needs about 11,158 known words to cover 95% of it, 26,990 for 98%
  Vocabulary     █████░░░░░   51
  Syntax         █░░░░░░░░░   15
  Variety        ████░░░░░░   40
  Cohesion       ████████░░   77
  Predictability ██████░░░░   63  ← biggest factor: dense or unusual phrasing
  Length         ████████░░   76
  Hardest part: CHAPTER XI. (65/100); easiest: CHAPTER XX. (26)
```

## What it does

- **Scores difficulty on separate dimensions**, so you see *why* a book is hard, not just one number:
  - vocabulary, sentence structure, how ideas link, and how predictable the phrasing is
  - for Arabic, also word forms, missing vowels (tashkeel) and dialect
- **Works in English and Arabic**, with a separate scale and level for each language.
- **Learns your level** from books you rate. After 8 ratings in a language, it also learns which kinds of difficulty matter most to *you*.
- **Points out the hardest and easiest chapter** of each book.
- **Reads `.epub`, `.mobi` / `.azw3` (DRM-free Kindle files), `.txt` and `.pdf`.** It skips the table of contents, notes, index, acknowledgments and similar extras.
- **Every dimension counts.** Each one carries at least 5% of the book score, so the one number reflects every kind of difficulty.
- **Fitted on real data:** the weights come from 4,724 English passages (CLEAR) and 1,922 Arabic documents (BAREC) with known difficulty, and the Arabic score is checked on a five-set benchmark of school books, learner texts and whole books.

## Install

You need [uv](https://docs.astral.sh/uv/). It installs Python 3.12 for you.

```sh
git clone https://github.com/Soliman-Elhassanein/book-difficulty-scorer.git
cd book-difficulty-scorer
uv sync                        # Python 3.12 and the libraries (about 1.5 GB with torch, CPU build)
uv run camel_data -i light     # Arabic morphology and dialect data (about 500 MB, once)
```

These download themselves the first time they're needed:

- the language models: `distilgpt2` for English and `aubmindlab/aragpt2-base` for Arabic
- Stanza's Arabic parser

## Quick start

1. **Put books in `books/`**: `.epub`, `.mobi`, `.azw3`, `.txt` or `.pdf`. The folder is gitignored.
2. **Set your level.** Rate a book you've finished, where 50 means "just right, some effort":

   ```sh
   uv run books finished "books/A Book I Read.epub" 50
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
| `books next [FOLDER]` | Score every book in a folder (default `books/`) and rank them for you. |
| `books level` | Show your level, vocabulary estimate and rated books, per language. |
| `books test en\|ar` | Yes/no vocabulary test that gives a starting level. |
| `books report [FOLDER] [--books DIR]` | Write one results table per language (default `results/`). `--books DIR` lists only the books in that folder. |

Run each one as `uv run books …`. The first score of a full novel takes from 20 seconds to a few minutes. After that it's saved, so it's instant.

## How it scores

Each book gets a 0–100 score on each dimension, where higher means harder. The dimensions are combined with fitted weights into one difficulty score.

| Dimension | What it measures | Language |
|---|---|---|
| Vocabulary | English: how many of the most common words you'd need to know to cover 95% of the text (base forms, names removed). Arabic: the mean SAMER readability level (1–5, rated by people) of the words | both |
| Syntax | Words per sentence and parse-tree depth, meaning how deeply clauses nest | both |
| Variety | MTLD, a measure of word variety that doesn't depend on text length | both |
| Cohesion | How often neighbouring sentences share content words, and how many linking words ("because", "therefore") there are | both |
| Predictability | How surprised a language model is by each word | both |
| Morphology | Clitics per word and broken plurals | Arabic |
| Tashkeel | Unvoweled words with more than one possible reading | Arabic |
| Register | Share of text not in Modern Standard Arabic | Arabic |
| Length | Total words (small fixed weight) | both |

**Fitted weights:**

| Language | Weights | Accuracy on held-out data |
|---|---|---|
| English | syntax 0.42, predictability 0.29, vocabulary 0.19, variety 0.05, cohesion 0.05 | r = 0.60. Beats every classic formula but one (CAREC, 0.61), and Flesch–Kincaid (0.52). |
| Arabic | syntax 0.43, vocabulary 0.27, and 0.05 each for variety, cohesion, predictability, morphology, tashkeel and register | r = 0.71 |

Every dimension carries at least 0.05. Length adds a fixed 0.05 in both languages.

**Arabic benchmark** (Spearman ρ between book score and label, before → now): school textbooks by grade 0.73 → 0.75, Saudi school passages 0.63 → 0.75, whole Hindawi books 0.59 → 0.73, adult-learner texts (CEFR) 0.33 → 0.39. Details and the one set that still runs backwards are in [doc/calibration.md](doc/calibration.md#arabic-benchmark).

- **Research:** why each dimension is there is in [doc/research/difficulty-dimensions.md](doc/research/difficulty-dimensions.md).
- **Fitting:** how the weights were fitted is in [doc/calibration.md](doc/calibration.md).

## How it finds your level

- **Your level** is the book score that would feel "just right" (50) to you. Each rating gives one estimate: *book score + 50 − your rating*. Newer ratings count more, so your level follows your progress.
- **After 8 ratings in a language**, a personal model learns how much each dimension matters to you. For example, it can learn whether long sentences bother you more than rare words.
- **The vocabulary test** counts as one extra rating, so you have a level from day one.

**The verdict** compares how hard the book should feel to you against 50:

| How it should feel, minus 50 | Verdict |
|---|---|
| under −15 | too easy |
| −15 to −5 | easy |
| −5 to +5 | comfortable |
| **+5 to +15** | **slightly harder: a good stretch** |
| over +15 | too hard for now |

## Results

[doc/example-scores.md](doc/example-scores.md) has scores for 101 public-domain books: 100 classics from Project Gutenberg and *Kalila wa Dimna*. It lists every dimension and each book's hardest chapter.

For tables ranked against *your* level, run `uv run books report`. It writes `results/english-books.md` and `results/arabic-books.md`. They contain your ratings, so `results/` stays out of git.

## Documentation

| Document | What's in it |
|---|---|
| [doc/example-scores.md](doc/example-scores.md) | Example scores for 101 public-domain books |
| [doc/how-it-works.md](doc/how-it-works.md) | How the code works: the pipeline, each module, the data files, and how to extend it |
| [doc/calibration.md](doc/calibration.md) | How the weights were fitted, accuracy, the Arabic benchmark, and where the Arabic data misleads |
| [doc/research/difficulty-dimensions.md](doc/research/difficulty-dimensions.md) | Research on what makes text hard, with references |
| [doc/research/raw/](doc/research/raw/) | The seven source reports behind that research |

## Project layout

```text
book_difficulty/   the package
  cli.py           the books command
  extract.py       reading epub, mobi, txt and pdf into chapters
  english.py       English analysis (spaCy)
  arabic.py        Arabic analysis (CAMeL Tools, Stanza)
  predict.py       language-model surprise
  pipeline.py      chapters -> sentences for the right language
  score.py         measures -> 0-100 dimensions -> one score
  reader.py        your level, personal model, verdicts
  vocabtest.py     the yes/no vocabulary test
  calibrate.py     fitting weights on CLEAR and BAREC
  benchmark.py     checking the Arabic score on five labelled sets
  weights.json     the fitted anchors and weights
tests/             pytest suite
doc/               documentation and research
books/, data/      your books, ratings and caches (not in git)
results/           your tables from `books report` (not in git)
```

## Development

```sh
uv run pytest                                  # 37 tests
uvx ruff check book_difficulty tests           # lint
uv run python -m book_difficulty.calibrate     # refit weights; downloads CLEAR and BAREC to data/calibration/
uv run python -m book_difficulty.benchmark     # Arabic benchmark; downloads its sets to data/benchmark/ (~700 MB)
```

After a recalibration, your library rescores in seconds, because each book's raw measures are saved.

## Limits

- **Scores sort books into bands; small gaps don't mean much.** Two books a few points apart may feel the same.
- **The scales come from school texts for native readers.** That's CLEAR for English and BAREC for Arabic. The personal model is what adapts the weights to you.
- **English and Arabic scores are on different scales**, so the tool keeps a separate level for each.
- **Arabic predictability and tashkeel only carry the minimum weight (0.05).** The Arabic training data runs them backwards, because its vowel marks follow the source, not the level. For ornate prose, high bars on these mean the book is harder than its score says.
- **The Arabic weights are fitted on native-speaker schooling.** On texts leveled for adult learners the score is still weak (ρ 0.39), because learners find words harder and long sentences relatively less so. Rate your books: after 8 ratings the personal model adapts the weights to you.
- **PDFs need a text layer, and Arabic PDFs often extract badly.** Prefer EPUB or TXT.
- **Kindle files must be DRM-free.** Books bought from the Kindle store usually aren't.

## Data and licences

- **CLEAR corpus** (Crossley et al.): CC BY-NC-SA 4.0.
- **BAREC corpus** (Elmadani, Habash & Taha-Thomure, 2025): CC BY-SA 4.0.

Both are downloaded at calibration time; only the fitted numbers are stored here. Your books, ratings, caches and personal results stay in `books/`, `data/` and `results/`, which are not in git.
