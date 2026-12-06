# How it works

A guide to the code: what happens between "here is a book" and "this is a good stretch for you", where each step lives, and how to change it. For *why* each dimension exists, see [research/difficulty-dimensions.md](research/difficulty-dimensions.md). For how the weights were fitted, see [calibration.md](calibration.md).

## The pipeline

```text
book file ──extract.py──▶ chapters ──english.py / arabic.py──▶ sentences ──predict.py──▶ + surprise
                                                                                         │
            verdict ◀──reader.py── book score + dimensions ◀──score.py── raw measures ◀──┘
               ▲
     your ratings (data/ratings.json), vocabulary test (data/tests.json)
```

1. **Read** the file into `(title, text)` chapters.
2. **Analyse** each sentence for the book's language: its length, parse depth, the frequency rank of each word, content words, linking words, and for Arabic also clitics, vowels and dialect.
3. **Add surprise** per word from a language model, on a spread-out sample of passages.
4. **Measure** the whole book and each chapter: averages, the vocabulary needed for 95% and 98% coverage, MTLD, and so on.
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

**Plain text and PDF:** split at headings that `HEADING` matches: "Chapter IV", "Part Twenty-One", "الفصل الثالث" and so on. A table of contents (a run of repeated headings with little text under them) is dropped.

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

**English** uses spaCy (`en_core_web_sm`). A word counts as common if either its lemma or its written form ranks high, because wordfreq ranks written forms and spaCy's lemmas are sometimes off.

**Arabic** uses CAMeL Tools for lemmas, clitics and broken plurals, and to count each unvoweled word's possible readings. It adds these keys:

| Key | Meaning |
|---|---|
| `samer` | the SAMER readability level (1–5) of each word's lemma, for the words the lexicon has |
| `clitics` | number of attached prefixes and suffixes (و، ب، ال، pronouns…) |
| `bplural` | number of broken plurals |
| `ambig` | number of unvoweled content words with more than one reading (case endings ignored) |
| `voweled` | number of words carrying short-vowel marks |
| `dialect` | `True` / `False` from CAMeL's 26-dialect model, judged on 5-sentence windows, because single sentences were unreliable |

The SAMER lexicon (Al Khalil, Habash & Jiang 2020) is 26,000 lemmas, each rated 1–5 by three language professionals. It downloads to `data/lexicons/` on first use. Its GitHub repo is MIT-licensed, but NYU's own page lists it as research-only, so it stays out of git.

Arabic `depth` comes from Stanza's parser on a sample of 400 sentences, since parsing is slow; the other sentences keep `None`. Arabic text with few full stops is cut into pieces of at most 80 words.

### `predict.py`: surprise per word

`add_surprisal` groups sentences into passages of about 150 words and scores up to 60 evenly spaced passages with a small language model (`distilgpt2` for English, `aragpt2-base` for Arabic). Each sentence in a scored passage gets `bits`: the model's total surprise divided by the number of *words*.

It divides by words, not model tokens, because per token, long jargon looks easy: the model guesses "-ological" once it has seen "phenomen-".

### `pipeline.py`

`score_chapters(chapters, lang)` runs the right language module, adds surprise, and calls `score.score_book`.

### `score.py`: measures to scores

`raw_measures(sentences)` computes these book-level measures:

| Measure | Meaning | Dimension |
|---|---|---|
| `n95` | frequency rank you'd need to know to cover 95% of the running words | vocabulary (English) |
| `samer` | mean SAMER level of the words, Arabic | vocabulary (Arabic) |
| `n98` | the same for 98% (used for your vocabulary estimate, not the score) | none |
| `coverage` | share of words covered at 1k, 2k … 100k known words | none |
| `mtld` | word variety | variety |
| `sentence_len` | words per sentence | syntax |
| `depth` | mean parse depth | syntax |
| `overlap` | share of neighbouring sentences that share a content word | cohesion |
| `conn` | linking words per 100 words | cohesion |
| `bits` | mean surprise per word | predictability |
| `clitics`, `bplural` | per word, Arabic | morphology |
| `ambig` | per word, Arabic | tashkeel |
| `dialect` | share of non-MSA sentences, Arabic | register |
| `words` | total words | length |

`DIMENSIONS` lists which measures feed which dimension, and `LANG_DIMENSIONS` overrides it per language: Arabic vocabulary is `samer`, because wordfreq ranks barely track Arabic difficulty. Arabic `n95` is still worked out, for coverage and your vocabulary size.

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

- **Real words** are base forms of content words, checked with spaCy or CAMeL Tools.
- **Made-up words** are built from the letter patterns of real words, then checked to appear in no word list (and, for Arabic, to get no analysis from the morphological analyzer).

`estimate` corrects each band's hit rate for guessing: *(hits − false alarms) ÷ (1 − false alarms)*. It then adds up the band sizes.

### `calibrate.py`

Fits `weights.json` from CLEAR (English) and BAREC (Arabic). The method and results are in [calibration.md](calibration.md). Two design points:

- **Directions come from the research.** Each measure's direction is fixed in `DIRECTION`; the data only decides the weights. Where a corpus disagrees with the research, the measure keeps its research direction, and it's listed under `fit.against_research_direction` in `weights.json`.
- **Every dimension counts.** Each dimension gets at least `MIN_WEIGHT` (5%) of the book score, so the one number reflects every kind of difficulty. `_floored_weights` does this exactly, as a non-negative least squares fit.
- **Measures are cached.** Measures for every passage are saved in `data/calibration/measures-<lang>-v<VERSION>.json`, so refitting is quick.

### `benchmark.py`

Checks the Arabic score against five labelled sets that are independent of the fit, and compares two calibrations on the same measured texts: `uv run python -m book_difficulty.benchmark --compare OLD_WEIGHTS.json`. The sets and results are in [calibration.md](calibration.md#arabic-benchmark).

### `cli.py`

This is the `books` command. `analyze(path, library)` is the only entry point that scores a file, and it decides whether a saved score can be reused:

| Saved entry | Action |
|---|---|
| Same file and same `score.VERSION` for its language (`stamp`), same calibration | reuse as is |
| Same `stamp`, calibration changed | `score.rescore` from saved measures (instant) |
| Anything else | full analysis |

## Data files

All of these are in `data/`, which is gitignored.

**`library.json`:** one entry per scored book, keyed by its absolute path:

```text
path, name, lang ("en"/"ar"),
stamp        "v<VERSION>:<size>:<mtime>"  (changes when the file or scoring code changes)
calibration  hash of this language's weights.json section
score        0-100
dims         {dimension: 0-100}
raw          {measure: value}           (see the score.py table)
coverage     {"1000": share, …, "100000": share}
sections     [{title, words, raw, score}]
```

**`ratings.json`:** `{book path: {"rating": 0-100, "date": ISO time}}`

**`tests.json`:** `{"en"/"ar": {"size": known words, "date": ISO time}}`

**`calibration/`:** the downloaded corpora and the cached measures.

## Changing things

**A new measure:**

1. Compute it per sentence in `english.py` / `arabic.py`, or directly in `score.raw_measures`.
2. Add it to a dimension in `score.DIMENSIONS`.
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

`tests/test_book_difficulty.py` covers:

- chapter reading for txt, EPUB 2 and EPUB 3
- the English and Arabic analysis and predictability
- the scoring math and the fast rescore
- the reader model, including the personal model
- the vocabulary test scoring
- the calibration's direction rule and the minimum weight
- the command-line flow and reports

The scoring tests use a small fixed calibration, so they don't depend on `weights.json`.
