# How it works

A guide to the code: what happens between "here is a book" and "this is a good stretch for you", where each step lives, and how to change it. For *why* each dimension exists, see [research/difficulty-dimensions.md](research/difficulty-dimensions.md). For how the weights were fitted, see [calibration.md](calibration.md).

## The pipeline

```text
book file ──extract.py──▶ chapters ──english.py / arabic.py (+ segment.py)──▶ sentences ──predict.py──▶ + surprise
                                                                                                         │
                               verdict ◀──reader.py── book score + dimensions ◀──score.py── raw measures ◀┘
                                  ▲
                        your ratings (personal/ratings.json), vocabulary test (personal/tests.json)
```

1. **Read** the file into `(title, text)` chapters.
2. **Analyse** each sentence for its language: length, parse depth, noun modifiers, passives, content-word rarity, psycholinguistic word load (English), morphology/vowels/register (Arabic), linking words, and neural readability (ReadABERT or BAREC).
3. **Add surprise** per word from a language model, on a spread-out sample of passages.
4. **Measure** the whole book and each chapter: averages, 90th percentiles, 95%/98% coverage ranks, MTLD, and Jaccard overlap.
5. **Score**: map each measure to 0–100, average the measures within each dimension, and combine the dimensions by their fitted weights.
6. **Compare** the book with your level to predict how hard it will feel, and give a verdict.

Steps 1–4 are the slow part, from 20 seconds to a few minutes per book. Their output is saved, so steps 5–6 are instant.

## Modules

### `extract.py`: files to chapters

`read_chapters(path)` returns `[(title, text)]` in reading order.

**EPUB:**

- Sections come from the book's own table of contents: `toc.ncx` (EPUB 2) or the `nav` document (EPUB 3).
- A contents entry often points to an anchor *inside* a file, because EPUB tools often split files by page count. So `_epub_parts` cuts each file at those anchors.
- A file with no contents entry continues the section before it.
- When the book has no table of contents, the page's own `<h1>`–`<h3>` heading is used instead.

**Kindle (`.mobi`, `.azw`, `.azw3`):** the `mobi` package unpacks DRM-free files. Newer files become an EPUB, which is read as above. Older ones become one HTML file with page breaks (`<mbp:pagebreak>`), and each page becomes a section:

- A section's title is its first line. A bare chapter number joins the line after it ("1" + "The Beginning").
- A page under 100 words is a title page, so its title names the next section. A numbered or "Chapter" title of the next section's own wins over a part divider.

**Plain text and PDF:** stripped of standard Project Gutenberg framing (`*** START / END OF ... ***`) in the outer quarters and `[Illustration...]` tags on `.txt` files, then split at headings that `HEADING` matches: "Chapter IV", "Part Twenty-One", "الفصل الثالث" and so on. A table of contents (a run of repeated headings with little text under them) is dropped.

**Not the book:**

- `NOT_THE_BOOK` drops sections by title: acknowledgments, copyright pages, notes, the index, and their Arabic equivalents.
- When an EPUB or Kindle book has chapter titles ("Chapter 4", "4 The Title", "Prologue", "Conclusion"…), only the run from the first to the last is kept. That cuts reading-group guides and excerpts placed after the story.

**Small pieces:** sections under 300 words are merged into the next one.

`detect_language` picks `ar` or `en` by counting Arabic letters against Latin ones.

### `english.py` and `arabic.py`: chapters to sentence facts

Both modules return one dict per sentence:

| Key | Meaning |
|---|---|
| `ch` | chapter index |
| `text` | the sentence with names replaced by a common name (for the language model) |
| `n` | number of words |
| `depth` | parse-tree depth: the longest chain of links from a word to the main verb |
| `lemmas` | base forms of the words, names removed |
| `ranks` | wordfreq frequency rank of each word (1 = most common; 1,000,000 = not in the top 100,000) |
| `content` | set of noun, verb and adjective lemmas, used for cohesion |
| `conn` | number of linking words |

**English** uses spaCy (`en_core_web_sm`), `wordfreq`, and three downloaded psycholinguistic lexicons cached in `data/lexicons/` (Brysbaert concreteness, Kuperman age of acquisition, and Brysbaert word prevalence). Long sentences over 150 words are sliced into bounded segments instead of discarded; proper nouns are filtered from vocabulary counts while keeping ALL-CAPS/title-case ordinary English words (`"COMMONWEALTH"`); contiguous `PERSON` spans become a single `"Tom"` for language-model scoring without mangling places or possessives; and `tareknaous/readabert-en` scores CEFR sentence readability (`readabert`) on up to 600 evenly sampled sentences.

**Arabic** uses CAMeL Tools (`BERTUnfactoredDisambiguator` on GPU with MLE fallback) for lemmas, clitics, broken plurals and context-dependent ambiguity, ARASEG (`segment.py`) for punctuation-free sentence splitting, SAMER readability levels (`samer`, `samer_hard`) cached in `data/lexicons/`, CAMeL's CA-vs-MSA log-likelihood contrast (`ca_msa_llr.tsv`) plus dialect ID for register, and `CAMeL-Lab/readability-arabertv2-d3tok-reg` (`barec`) on sampled sentences. Stanza parses a 400-sentence sample for `depth`.

Long runs are cut at 150 words (English) or 80 words (Arabic).

### `predict.py`: surprise per word

`add_surprisal` groups sentences into passages of about 150 words and scores up to 60 evenly spaced passages with a small language model (`EleutherAI/pythia-410m` for English, in half precision on the GPU; `aragpt2-base` for Arabic). Each sentence in a scored passage gets `bits`: the model's total surprise divided by the number of *words*.

It divides by words, not model tokens, because per token, long jargon looks easy: the model guesses "-ological" once it has seen "phenomen-".

### `pipeline.py`

`score_chapters(chapters, lang)` runs the right language module, adds surprise, and calls `score.score_book`.

### `score.py`: measures to scores

`raw_measures(sentences)` computes these book-level measures:

| Measure | Meaning | Dimension |
|---|---|---|
| `zipf_cont`, `poly_3syl`, `prev_hard` | content-word Zipf rarity, 3+ syllable share, <90% known share (English) | vocabulary |
| `samer`, `samer_hard` | content-word SAMER level (1–5) and hard/OOV share (Arabic) | vocabulary |
| `aoa`, `aoa_p90`, `abstract` | Kuperman AoA (mean/p90) and reverse Brysbaert concreteness (English) | word_load |
| `n95`, `n98`, `coverage` | frequency ranks for 95%/98% coverage and bands (coverage / `reader.py`) | none |
| `mtld` | word variety | variety |
| `sentence_len`, `sent_len_p90`, `depth` | words per sentence (mean/p90), parse depth (+ `noun_mods`, `passive` in EN) | syntax |
| `overlap`, `conn` | Jaccard content-word overlap between neighbouring sentences; linking words per 100w | cohesion |
| `bits` | mean surprise per word | predictability |
| `clitics`, `bplural` | per word, Arabic | morphology |
| `ambig` | context-unvoweled homograph/OOV rate, Arabic | tashkeel |
| `dialect`, `classical` | non-MSA share and Classical-vs-MSA contrast, Arabic | register |
| `readabert`, `readabert_p90` | ReadABERT CEFR level (mean/p90, English) | readability |
| `barec`, `barec_p90` | BAREC sentence readability (mean/p90, Arabic) | readability |
| `words` | total words | length |

`DIMENSIONS` lists default measures, and `LANG_DIMENSIONS` overrides language-specific dimensions for both `en` and `ar`. `n95`, `n98`, and `coverage` are always computed for reader-level and lookup coverage estimates.

**Anchors:** each measure is mapped to 0–100 by two anchors in `weights.json`. When the low anchor is larger than the high one, the scale runs backwards: for example, *more* linking words means *easier*. `n95` and `words` are compared on a log scale.

**Combining:** a dimension is the mean of its measures. The book score is the weighted mean of the dimensions, where length has a fixed weight of 0.05. Dimensions missing for a book are left out of the mean.

**Chapters:** each chapter is measured and scored the same way. Chapters under 1,500 words are combined with the next one. Books without chapter headings use 3,000-word parts.

**Rescoring:** `rescore(book, lang)` rebuilds every score from the saved raw measures. A recalibration therefore only redoes this cheap step.

### `reader.py`: your level and the verdict

**`level(lang, …)`: your level.** Each rating of a finished book gives one estimate: *book score + 50 − rating*. A book scoring 40 that felt 60 puts you at 30. The estimates are averaged, with each older one counting 0.8× the next newer one. A vocabulary test result counts as one more estimate.

**`predicted_feel(book, …)`: how hard a book should feel to you.** With fewer than 8 ratings in the language, it is *book score − your level + 50*. With 8 or more, `_personal_weights` fits your ratings on the book's dimensions by ridge regression:

- The fit is pulled toward the calibrated weights (`RIDGE = 2000`), so a few odd ratings can't throw it off.
- Newer ratings count more.

The result is kept between 0 and 100.

**`verdict(feel)`: the band.** It compares the predicted feel with 50 and picks a band from `BANDS`. "Slightly harder" means 5 to 15 points above 50.

**`vocab_size(…)`: words you know.** A book that felt 50 is assumed to be read at 98% coverage, and one that felt 100 at 95%. Each rated book's coverage curve is inverted at that target, and the results are averaged on a log scale.

### `vocabtest.py`

The test shows 56 real words (8 from each frequency band, up to rank 64,000) mixed with 20 made-up words.

- **Real words** are base forms of content words, checked with spaCy + Brysbaert prevalence (English, removing names and brands) or CAMeL Tools (Arabic).
- **Made-up words** are built from the letter patterns of real words, then checked to appear in no word list (and, for Arabic, to get no analysis from the morphological analyzer).

`estimate` corrects each band's hit rate for guessing: *(hits − false alarms) ÷ (1 − false alarms)*. It then adds up the band sizes.

### `calibrate.py`

Fits `weights.json` from CLEAR (English) and BAREC (Arabic). The method and results are in [calibration.md](calibration.md). Two design points:

- **Directions come from the research.** Each measure's direction is fixed in `DIRECTION`; the data only decides the weights. Where a corpus disagrees with the research, the measure keeps its research direction, and it's listed under `fit.against_research_direction` in `weights.json`.
- **Every dimension counts.** Each dimension gets at least `MIN_WEIGHT` (5%) of the book score, and the neural `readability` dimension is capped at `MAX_NEURAL_WEIGHT` (30%), fit on a separate dev split via `_neural_blend`.
- **Measures are cached.** Measures for every passage are saved in `results/calibration/measures-<lang>-v<VERSION>.json`, so refitting is quick.

### `benchmark.py` and `benchmark_en.py`

Check whether the scores rank texts in the order humans and exams put them:
- English (`uv run python -m book_difficulty.benchmark_en`): OneStopEnglish parallel articles, UniversalCEFR Cambridge Exams, UniversalCEFR ELG, and held-out CLEAR (`report-en.md`).
- Arabic (`uv run python -m book_difficulty.benchmark`): Emarati, DARES, GLOSS, AraEyebility, Hindawi, and Classical OpenITI ladders/pairs (`report.md`).

### `cli.py`

This is the `books` command. `analyze(path, library)` is the only entry point that scores a file, and it decides whether a saved score can be reused:

| Saved entry | Action |
|---|---|
| Same file and same `score.VERSION` for its language (`stamp`), same calibration | reuse as is |
| Same `stamp`, calibration changed | `score.rescore` from saved measures (instant) |
| Anything else | full analysis |

## Data files

Three folders, all gitignored:

- **`data/`**: raw inputs you add or the tools download: your books (`data/books/`), catalogues (`data/catalogs/`), lexicons, the CLEAR/BAREC corpora (`data/calibration/`), benchmark sets (`data/benchmark/`) and the Standard Ebooks catalogue (`data/standard-ebooks/`).
- **`results/`**: everything computed from them: `library.db`, cached passage measures (`results/calibration/`), benchmark measures and reports (`results/benchmark/`). It can all be rebuilt by re-running the tools.
- **`personal/`**: your ratings and test results.

**`results/library.db`:** every scored book, in SQLite (`store.py`): your own files (`source = 'local'`) and the Standard Ebooks catalogue (`source = 'standard-ebooks'`). `books` commands only use local books. Open it with any SQLite tool, DuckDB or pandas.

```text
books     one row per book
  id, path (unique: absolute file path, or the catalogue link), source, name, lang ("en"/"ar"),
  stamp        "v<VERSION>:<size>:<mtime>"  (changes when the file or scoring code changes)
  calibration  hash of this language's weights.json section
  score        0-100
  dim_*        one column per dimension, 0-100     (empty where the language lacks it)
  raw_*        one column per raw measure          (see the score.py table)
  cov_*        cov_1000 … cov_100000: share of the book's words covered by the top N words
sections  one row per chapter
  book_id → books.id, idx (chapter order), title, words, score, raw_* (the chapter's measures)
```

`catalogs.py` adds two searchable catalogue tables and genre/rating columns:

```text
gutenberg  every Project Gutenberg book (~75k): id, title, authors, language, issued, subjects, bookshelves
goodreads  the 10,000 most-rated Goodreads books: goodreads_id, title, authors, year, rating, ratings_count, tags
books      + genres         every source's labels in one lowercase list ("fiction; mystery; classics; …")
           + rating, rating_count, rating_source   Goodreads, else Open Library when 20+ people rated it
           + se_subjects, gutenberg_*, goodreads_*, openlibrary_*   each source's own match
```

Books are matched by title (without subtitle or series) plus author surname, allowing spelling drift (Dostoevsky / Dostoyevsky). Goodreads data stops in 2017, so newer books get their genres and rating from Open Library. Re-run `uv run python -m book_difficulty.catalogs` after scoring new books; re-scoring a book keeps its genre and rating columns. For example, mysteries a little above level 31, best rated first:

```sql
SELECT name, round(score, 1) AS score, rating FROM books
WHERE genres LIKE '%mystery%' AND score BETWEEN 33 AND 36 ORDER BY rating DESC;
```

**Estimated Lexile and ATOS (`levels.py`).** Each English book also gets `lexile_est` and `atos_est`, shown by `books check`. Lexile and ATOS are closed formulas, but their ingredients are published: Lexile uses sentence length and word frequency; ATOS uses sentence length, word length, word grade level and book length. `levels.py` fits a small linear model on our matching raw measures (log sentence length and content-word rarity for Lexile; sentence length, 3+ syllable share, age of acquisition and log book length for ATOS) to the published values collected for our books (`lexile_benchmark.py`), with a robust loss because some published values belong to adapted editions, and leaves plays and poetry out (Lexile does not measure them). Cross-validated error: Lexile ±62L median (ρ 0.77, 376 books), ATOS ±0.9 grade levels median (ρ 0.69, 99 books). Coefficients are in `book_difficulty/levels.json`; refit with `uv run python -m book_difficulty.levels` and fill existing books with `… levels backfill`. These are estimates in each system's units, not official measures.

New measures get their column on first save, and an old `library.json` next to it is moved in automatically. For example, the hardest chapter of each book:

```sql
SELECT b.name, s.title, MAX(s.score) FROM sections s JOIN books b ON b.id = s.book_id GROUP BY b.id;
```

**`personal/`:** your own reading data, kept out of this repo. Make it a separate git repo (`git init personal`) to version it; it has no remote, so it can't be pushed by accident.

- **`ratings.json`:** `{book path: {"rating": 0-100, "date": ISO time}}`
- **`tests.json`:** `{"en"/"ar": {"size": known words, "date": ISO time}}`

**`calibration/`:** the downloaded CLEAR and BAREC corpora and the cached measures.

**`lexicons/`:** downloaded psycholinguistic norms (English) and SAMER / CA–MSA frequency tables (Arabic).

**`benchmark/`:** downloaded benchmark corpora, cached measures, and benchmark reports (`report-en.md`, `report.md`).

## Changing things

**A new measure:**

1. Compute it per sentence in `english.py` / `arabic.py`, or directly in `score.raw_measures`.
2. Add it to a dimension in `score.DIMENSIONS` or `score.LANG_DIMENSIONS`.
3. Give it a research direction in `calibrate.DIRECTION` and add it to `calibrate.RATE_MEASURES`.
4. Bump that language's `score.VERSION`, so its cached measures and saved books are redone.
5. Run `uv run python -m book_difficulty.calibrate`.

**Different "stretch" bands:** edit `reader.BANDS`.

**A new language:**

1. Write a module with the same `sentences(chapters)` contract.
2. Route to it in `pipeline.sentences` and `extract.detect_language`.
3. Add a language model in `predict.MODELS`.
4. Add a labelled corpus to `calibrate._items`.

## Tests

`tests/test_book_difficulty.py` (49 tests) covers:

- chapter reading for txt (including Project Gutenberg boilerplate cleanup), EPUB 2, EPUB 3 and Kindle
- English and Arabic analysis (sentence slicing, Jaccard overlap, clean `PERSON` replacement, lexicons, ARASEG, SAMER, register) and predictability
- the scoring math and the fast rescore
- the reader model, including the personal model
- the vocabulary test filter and guessing-corrected scoring
- calibration direction/weight rules and both benchmark scorers (`benchmark.py`, `benchmark_en.py`)
- the command-line flow and reports

The scoring tests use a small fixed calibration, so they don't depend on `weights.json`.
