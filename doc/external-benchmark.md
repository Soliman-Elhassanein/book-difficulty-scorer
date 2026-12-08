# External benchmark: Lexile and ATOS

The score is never trained on Lexile or ATOS. These two widely used commercial readability measures serve as an **outside check**, and as the targets of two small **estimators**, so every English book also gets an estimated Lexile and ATOS. Code: `book_difficulty/lexile_benchmark.py` (matching and report) and `book_difficulty/levels.py` (estimators). Where the published values come from is in [data.md](data.md#published-levels-lexile-atos-grade).

**Contents:**
- [What Lexile and ATOS are](#what-lexile-and-atos-are)
- [Collecting and cleaning published values](#collecting-and-cleaning-published-values)
- [Matching values to our books](#matching-values-to-our-books)
- [Results](#results)
- [Estimated Lexile and ATOS](#estimated-lexile-and-atos)
- [Reproducing it](#reproducing-it)

## What Lexile and ATOS are

| | Lexile (MetaMetrics) | ATOS (Renaissance, Accelerated Reader) |
|---|---|---|
| Scale | ~BR (beginning reader) to ~2000L | US grade level, ~0.0 to ~13 |
| Published ingredients | sentence length and word frequency | sentence length, word length, word grade level, and **book length** |
| Formula | closed | closed |
| Measures plays and poetry? | no (labelled NP, "non-prose") | yes |
| Our use | evaluation, estimator target | evaluation, estimator target |

Both are mostly about **sentences and words**, and neither looks at content, predictability or abstractness. Agreement with them is therefore a partial check. A book can be hard for reasons neither measures (Hemingway is famously "easy" by Lexile), and we sometimes disagree on purpose.

## Collecting and cleaning published values

`lexile_benchmark.records()` reads every source (Amazon, Libby, Open Library, the OverDrive sample, and the publisher, school and library CSVs) into rows of `(title, author, lexile, atos, grade, source)`. A value belongs to **one edition**, and adapted editions score much lower than the original, so rows are cleaned first:

- **Adaptations dropped:** a regular expression (`ADAPTED`) over the title, subtitle, series, publisher and imprint removes retellings, abridgements, graphic novels, graded readers, study guides and similar editions. It matches words like "retold", "abridged", "graphic", "manga", "Classic Starts", "Calico", "for young readers", "Penguin Readers", "SparkNotes", "workbook" and "level 3".
- **Lexile codes:** GN (graphic novel), HL (high-low) and NP (non-prose) values are dropped. AD (adult-directed) keeps its number. BR (beginning reader) becomes negative.
- **Libby specifics:**
  - English e-books and audiobooks only.
  - A Lexile of `0` means "not measured" and is dropped.
  - **One vote per distinct record:** Libby lists the same book many times over (reprints, audiobooks), so rows with the same title, author and level count once. Without this, 94 identical *Moby Dick* reprints at 740L outvoted every other source.
- **Amazon:** the lower end of the publisher grade range ("3 - 7" → 3, "Kindergarten and up" → 0, "Preschool - 2" → −1) is kept as a third, coarser reference.

**After cleaning:** 410,090 usable rows.

## Matching values to our books

A book matches a row when (`catalogs._main_title`, `catalogs._surnames`, `catalogs._same_author`):

1. **The title is an exact match after normalisation:**
   - lowercase, with accents, apostrophes (straight and curly) and punctuation removed, and "&" turned into "and"
   - a leading "The", "A" or "An" dropped
   - everything after `:` `;` `(` `[` or ` - ` cut off, so subtitles and series names don't block a match
2. **The authors share a surname,** allowing 80% string similarity for transliteration drift (Dostoevsky / Dostoyevsky).

**When a book matches several values** (several editions or sources), its value is the median of the top cluster: the values within 150L (Lexile), 1.0 (ATOS) or 2 grades of the 80th-percentile value. Adaptations that slipped through only ever pull a value down, so the high end is trusted. Plays and poetry are excluded from Lexile comparisons.

**Coverage:** 1,281 of our scored English books match at least one value. 1,018 have a Lexile (657 of them confirmed by two or more independent sources; Libby and the OverDrive sample count as one source), 383 have an ATOS, and 541 have an Amazon grade range.

## Results

Under the current calibration (v8), from `results/benchmark/lexile/report.md`:

| Comparison | Our book score | Sentence length alone | Content-word rarity alone |
|---|---|---|---|
| All books vs Lexile (1,018) | ρ 0.60 | ρ 0.70 | ρ 0.30 |
| Lexile from 2+ sources (657) | ρ 0.61 | ρ 0.77 | ρ 0.35 |
| All books vs ATOS (383) | **ρ 0.58** | ρ 0.44 | ρ 0.20 |
| All books vs Amazon grade (541) | **ρ 0.41** | ρ 0.05 | ρ 0.11 |

**Error in each system's units.** Our score is converted with a straight line fitted 10-fold, so each book is converted by a line that never saw it. Prose books only:

| | Lexile (937 books) | ATOS (335 books) |
|---|---|---|
| Our score, v8 | RMSE **199L**, MAE 145L, MSE 39,632 | RMSE **1.56**, MAE 1.12, MSE 2.42 |
| Our score, v7 (8 dimensions) | RMSE 199L, MAE 141L | RMSE 1.65, MAE 1.18 |
| Guessing the average | RMSE 243L, MAE 185L | RMSE 1.97, MAE 1.53 |
| The estimator trained on that system (below) | median error 68L, mean 113L | median error 0.73, mean 1.07 |

**What the results show:**
- **Sentence length beats our score on Lexile.** That's expected, because Lexile *is* mostly sentence length. Our score weighs many things Lexile ignores.
- **On ATOS and Amazon grades, our score beats any single measure.**
- **Biggest disagreements:** these are listed in the report. We score *The Canterbury Tales* far above its 500L (Middle English verse), and some long Dickens novels above their 640–760L. Lexile also rewards the long sentences of children's classics such as *The Wizard of Oz* (1031L).

**Each component's agreement with Lexile** (ρ):
- **Strongest:** the neural sentence level 0.71, parse depth 0.70, sentence length 0.70, the longest sentences 0.70, passive 0.61.
- **Middle:** age of acquisition 0.51.
- **Near zero or below:** language-model surprise −0.10, variety −0.02.

## Estimated Lexile and ATOS

`levels.py` fits one small linear model per system on our raw measures, using **only the ingredients each company publishes for its formula**. Each English book then gets `lexile_est` and `atos_est`, which `books check` shows and the database stores.

| Estimate | Inputs | Fitted on | Cross-validated error (5-fold) | Rank match |
|---|---|---|---|---|
| Lexile | log mean sentence length, content-word rarity | 937 prose books | median 68L, mean 113L | ρ 0.75 |
| ATOS | mean sentence length, 3+ syllable share, age of acquisition, log10 words | 335 prose books | median 0.73, mean 1.07 grades | ρ 0.66 |

**Fitting details:**
- **Robust loss:** the fit uses a Huber loss (scale 150L / 1.0 grade), because some published values belong to the wrong edition.
- **Prose only:** plays and poetry are left out.
- **Where the numbers live:** coefficients in `book_difficulty/levels.json`.

**Current coefficients:**
- **Lexile** ≈ 370 + 505 · ln(sentence length) + 170 · (content-word rarity)
- **ATOS** ≈ −7.8 + 0.109 · sentence length + 10.3 · (3+ syllable share) + 1.08 · age of acquisition + 1.30 · log10(words)

**Reading the signs:** content-word rarity is stored as the *negated* mean Zipf frequency (`raw_zipf_cont`), so its positive coefficient means rarer words raise the estimate, as in Lexile itself.

**These are estimates in each system's units, not official measures.** They inherit each system's blind spots, which is why the main score stays our own combined measure.

## Reproducing it

```sh
uv run python -m book_difficulty.amazon_levels      # Amazon extract (needs meta_Books.jsonl)
uv run python -m book_difficulty.libby              # Libby extract (needs the libby_records dump)
uv run python -m book_difficulty.lexile_benchmark   # match, compare, write results/benchmark/lexile/
uv run python -m book_difficulty.levels             # fit the estimators, write levels.json
uv run python -m book_difficulty.levels backfill    # fill lexile_est / atos_est for every book
```

**What the benchmark writes:**
- **`matches.csv`:** one row per matched book, with its values, source counts, our score, components and raw measures.
- **`report.md`:** the tables above plus the largest disagreements.

Both files contain the published values, so they stay in the gitignored `results/` folder.
