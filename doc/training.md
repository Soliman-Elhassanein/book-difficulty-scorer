# Training the English score (calibration v8)

How the English book score is built and fitted: the model, the training data, how every dataset's labels are mapped onto one 0–100 scale, the train/validation/test splits, the fitting procedure, and the results. The code is `book_difficulty/joint.py`; run it with `uv run python -m book_difficulty.joint`. The Arabic score is still fitted the older way, on BAREC alone; see [calibration.md](calibration.md).

**Contents:**
- [1. The model](#1-the-model)
- [2. The 18 components](#2-the-18-components)
- [3. Training data](#3-training-data)
- [4. Mapping every dataset's labels onto one scale](#4-mapping-every-datasets-labels-onto-one-scale)
- [5. Train / validation / test splits](#5-train--validation--test-splits)
- [6. Fitting](#6-fitting)
- [7. Final weights](#7-final-weights)
- [8. The 0–100 stretch](#8-the-0100-stretch)
- [9. Results](#9-results)
- [10. Known limitations](#10-known-limitations)
- [11. How v8 came about](#11-how-v8-came-about)
- [12. Reproducing it](#12-reproducing-it)

## 1. The model

The score is a **weighted average of 18 components**, then stretched to use the full 0–100 range:

```text
component_k = clip( 100 · (raw_k − low_k) / (high_k − low_k), 0, 100 )        one per measure, 0–100
s           = Σ_k  w_k · component_k        with  w_k ≥ 0.02,  Σ_k w_k = 1,  w_length ≤ 0.15
score       = clip( 2 + 96 · (s − s₁) / (s₉₉ − s₁), 0, 100 )                   the stretch (section 8)
```

- **`raw_k`** is a measure of the text, such as the average words per sentence or the language model's surprise per word.
- **`low_k`, `high_k`** (the *anchors*) turn each measure into a 0–100 component score. When `low_k > high_k` the scale runs backwards, because that measure gets *easier* as it rises.
- **`w_k`** are the weights. They're the only thing the training fits.

The model is deliberately simple. Every weight can be read as "how much this kind of difficulty counts", and each book's score breaks down into its 18 contributions (`books check` shows them).

**Before v8,** the 17 measures were first averaged into 8 *dimensions* (vocabulary, word load, syntax and so on), and only the dimensions had weights. Averaging hid which measure made a book hard, so v8 gives every measure its own weight. The 8 names survive only as display headings (`score.EN_GROUPS`).

## 2. The 18 components

All measures are computed per book (and per chapter) by `score.raw_measures` from the sentence facts produced by `english.py`. See [how-it-works.md](how-it-works.md) for the per-sentence analysis.

| Heading | Component | What it measures | Anchors: 0 → 100 | Source of the numbers |
|---|---|---|---|---|
| Vocabulary | `zipf_cont` | how rare the content words are (mean Zipf frequency, negated) | Zipf 5.29 → 4.20 | `wordfreq` |
| | `poly_3syl` | share of words with 3+ syllables | 0% → 26.4% | vowel-group syllable count |
| | `prev_hard` | share of content words that fewer than 90% of adults know | 0% → 13.5% | Brysbaert et al. 2019 word prevalence |
| Word load | `aoa` | average age at which the content words are learned | 4.3 → 8.9 years | Kuperman et al. 2012 |
| | `aoa_p90` | the age of the late-learned 10% of words | 5.6 → 13.1 years | Kuperman et al. 2012 |
| | `abstract` | how abstract the content words are (concreteness, negated) | 4.04 → 2.58 (of 5) | Brysbaert et al. 2014 |
| Syntax | `sentence_len` | average words per sentence | 6.6 → 53.7 | spaCy sentence split |
| | `sent_len_p90` | length of the longest 10% of sentences | 10 → 59 words | spaCy |
| | `depth` | average parse-tree depth | 2.6 → 9.6 | spaCy dependency parse |
| | `noun_mods` | modifiers per noun | 0.18 → 1.12 | spaCy |
| | `passive` | share of sentences with a passive | 0% → 89% | spaCy |
| Readability | `readabert` | CEFR level per sentence, average (1 = A1 … 6 = C2) | 1.7 → 4.8 | `tareknaous/readabert-en`, 600 sampled sentences |
| | `readabert_p90` | CEFR level of the hardest 10% of sentences | 2.0 → 5.0 | same |
| Predictability | `bits` | language-model surprise, bits per word | 3.9 → 7.7 | `EleutherAI/pythia-410m`, sampled passages, character names replaced |
| Variety | `mtld` | lexical variety, length-independent (MTLD on lemmas) | 25 → 111 | spaCy lemmas |
| Cohesion | `overlap` | content words shared by neighbouring sentences (reversed: less overlap = harder) | 19% → 0% | spaCy lemmas |
| | `conn` | linking words per 100 words (reversed) | 5.7 → 0 | fixed connective list |
| Length | `length` (`raw_words`) | total words, log scale | 2,000 → 250,000 words | |

**Where the anchors come from:**
- **17 text measures:** each one's **1st and 99th percentile on the CLEAR training passages** (`calibrate.py`, `EN_LOW_PCT`/`EN_HIGH_PCT`).
- **Length:** fixed, from 7 Project Gutenberg books ranging from *Peter Rabbit* (~1k words) to Kant (~209k words) (`calibrate.EN_BOOK_ANCHORS`).
- **Direction:** each measure's direction (harder as it rises, or easier) is fixed from the research in [research/difficulty-dimensions.md](research/difficulty-dimensions.md) (`calibrate.DIRECTION`), never from the data.

## 3. Training data

Seven labelled datasets, plus two sets of harder/easier pairs. **Lexile and ATOS are never used for training.** They're kept as an outside check (section 9 and [external-benchmark.md](external-benchmark.md)).

| Dataset | Unit | Texts | Label | Who set the label | Source | Licence |
|---|---|---:|---|---|---|---|
| **CLEAR** | passage, ~170 words | 4,724 | difficulty = −BT easiness (continuous) | ~1,800 teachers comparing passages in pairs, combined with a Bradley-Terry model | [CommonLit CLEAR corpus](https://github.com/scrosseye/CLEAR-Corpus) (Crossley et al. 2023) | CC BY-NC-SA 4.0 |
| **ELG** | passage, 80+ words | 711 | CEFR A1–C2 (1–6, half steps for "+") | experts | [UniversalCEFR `elg_cefr_en`](https://huggingface.co/datasets/UniversalCEFR/elg_cefr_en) | CC BY-NC 4.0 |
| **OneStopEnglish** | news article, in 3 versions | 567 (189 × 3) | Elementary / Intermediate / Advanced (1–3) | teachers rewriting the same article at 3 levels | [OneStopEnglishCorpus](https://github.com/nishkalavallabhi/OneStopEnglishCorpus) (Vajjala & Lučić 2018) | CC BY-SA 4.0 |
| **Amazon grade** | whole book | 541 | lower end of the publisher's grade range (0 = kindergarten … 12) | publishers | Amazon Reviews 2023 book metadata, matched to books we have the text of ([data.md](data.md#published-levels-lexile-atos-grade)) | research use |
| **Cambridge** | exam reading passage | 331 | CEFR A2–C2 (2–6) | Cambridge exam board | [UniversalCEFR `cambridge_exams_en`](https://huggingface.co/datasets/UniversalCEFR/cambridge_exams_en) | CC BY-NC-SA 4.0 |
| **Book tiers** | whole book | 32 | 1 picture books and first readers · 2 children's books · 3 ordinary adult novels · 4 famously hard | fixed by hand before scoring (`benchmark_en.BOOK_TIERS`) | Project Gutenberg | public domain |
| **McGuffey readers** | whole book | 7 | Primer = 0 … Sixth Reader = 6 | the series' own order | Project Gutenberg | public domain |
| **Same-content pairs** | 2 whole books | 23 pairs | which version is harder | fixed by hand before scoring (`benchmark_en.VERSION_PAIRS`) | Project Gutenberg | public domain |
| **Translation ladders** | whole books | 12 pairs (4 works) | expected order of translations, hardest first | fixed by hand (`benchmark_en.LADDERS`) | Project Gutenberg | public domain |

**Notes:**
- **Same-content pairs** are one text in two versions: an original against a retelling for children (*Faerie Queene* vs *Stories from the Faerie Queene, Told to the Children*), or 17th/18th-century verse against a modern prose translation (Pope's *Iliad* vs Butler's). The content is the same, so a difference in score can only come from the writing.
- **Translation ladders** are every English translation we have of the *Iliad*, *Odyssey*, *Divine Comedy* and *Aeneid*, in the expected order (Chapman → Pope → … → Butler). Each neighbouring step is one pair. These orders are less certain than the same-content pairs.
- **Amazon grades** are noisy: the grade range is often an interest age rather than a reading level. The fit handles this automatically (section 6).
- **Every text is measured with the same pipeline** used for books. The measures are cached in `results/calibration/` (CLEAR) and `results/benchmark/measures-en-v7.json` (the rest), and the Amazon books' measures come from `results/library.db`.

**In total:** 6,913 labelled texts (6,333 passages and 580 whole books) plus 35 pairs.

## 4. Mapping every dataset's labels onto one scale

The datasets use incompatible scales: CEFR is for foreign learners, grades for native children, the book tiers span picture books to Kant, and CLEAR has its own continuous units. A conversion table written by hand ("B2 = 50, grade 5 = 40") would be a guess, and the model would learn the guess's errors. So **each dataset's conversion is learned** together with the weights.

**Labelled datasets.** Each dataset *d* gets a straight line between our weighted average *s* and its labels:

```text
label  ≈  a_d + b_d · s          (b_d > 0: a harder label means a higher score)
```

So each label value corresponds to a point on our scale, `s = (label − a_d) / b_d`. That's the training **target** for the text: the label mapped onto the 0–100 scale. It's the `target_score` column of `results/joint/rows.csv`.

**Pair datasets** have no labels, only an order. Each pair becomes one condition on the score difference, with a learned slope:

```text
1  ≈  b_p · (s_harder − s_easier)
```

**The learned lines** (in units of the unstretched average *s*):

| Dataset | a_d | b_d | Texts used for the fit |
|---|---:|---:|---:|
| CLEAR | −1.615 | 0.0654 | 3,735 |
| ELG | 0.935 | 0.0813 | 569 |
| OneStop | −1.709 | 0.0890 | 453 |
| Amazon grade | −3.241 | 0.1391 | 433 |
| Cambridge | 0.267 | 0.0997 | 265 |
| Book tiers | −0.222 | 0.0564 | 26 |
| McGuffey | −3.752 | 0.1383 | 6 |
| Same-content pairs | — | 0.0539 | 19 pairs |
| Translation ladders | — | 0.1509 | 8 pairs |

**The same lines as a translation table** (where each label lands on the final 0–100 score):

| Label | → score |
|---|---|
| CEFR (Cambridge line) | A2 9 · B1 25 · B2 41 · C1 57 · C2 73 |
| CEFR (ELG line) | A1 0 · A2 3 · B1 22 · B2 42 · C1 61 · C2 81 |
| OneStopEnglish | Elementary 30 · Intermediate 48 · Advanced 66 |
| Book tiers | 1 → 16 · 2 → 44 · 3 → 72 · 4 → 100 |
| McGuffey readers | Primer 25 · 1st 36 · 2nd 48 · 3rd 59 · 4th 71 · 5th 82 · 6th 94 |
| Amazon grade (lower end) | 0 → 19 · 2 → 42 · 4 → 64 · 6 → 87 · 8+ → 100 |

The two CEFR sets learn similar lines, which they should, since they're the same scale.

**Categorical labels make clumps.** Every text with the same label gets the same target, so a dataset with 5 levels becomes 5 "towers" of targets. OneStop has 3 distinct targets for 567 texts, Cambridge 5, ELG 10 and the book tiers 4; only CLEAR is continuous. The fit treats the spread *within* a level as error. This adds noise rather than bias, because a "B2" label genuinely can't say which B2 passage is harder. Section 10 describes a possible improvement.

## 5. Train / validation / test splits

**Every dataset is split 60% / 20% / 20% on its own** (`joint._splits`):

- **Stratified by label:** within each dataset, units are sorted by label and dealt out in the repeating pattern train, validation, train, test, train. So every label level reaches all three splits.
- **Related texts stay together** (union-find over text ids):
  - the 3 OneStop versions of one article
  - every text of a work in the pairs and ladders (all *Iliad* translations together)
  - a book that appears in two sets (some McGuffey readers are also tier books)
- **CLEAR keeps its own test split** (20%, seed 7, the same 989 passages as before v8). Its validation set is a random quarter of its training part.
- **Small sets are dealt first,** so each of them reaches all three splits.

| Dataset | Train | Validation | Test |
|---|---:|---:|---:|
| CLEAR | 2,816 | 919 | 989 |
| ELG | 427 | 142 | 142 |
| OneStop | 339 | 114 | 114 |
| Amazon grade | 325 | 108 | 108 |
| Cambridge | 199 | 66 | 66 |
| Book tiers | 19 | 7 | 6 |
| McGuffey | 4 | 2 | 1 |
| **Texts in total** | **4,129** | **1,358** | **1,426** |
| Same-content pairs | 13 | 6 | 4 |
| Translation ladders | 4 | 4 | 4 |

**How the splits are used:**
- **Train:** fits the weights and lines.
- **Validation:** chooses the one setting that is tuned (section 6).
- **Final fit:** runs on **train + validation** (5,487 texts).
- **Test:** read once, for the report.

## 6. Fitting

`joint.fit` alternates two least-squares steps until the weights stop changing (within 1e-6, at most 60 rounds):

1. **Lines, with the weights held fixed:** score every training text, then fit each dataset's line `a_d, b_d` by ordinary least squares. Pair sets fit `b_p` through the origin.
2. **Weights, with the lines held fixed:** every text now gives one linear equation in the weights:

   ```text
   √share_d · (b_d / σ_d) · Σ_k w_k · component_k   ≈   √share_d · (label − a_d) / σ_d
   ```

   All equations from all datasets are stacked and solved together with bounded least squares (`scipy.optimize.lsq_linear`), with `0.02 ≤ w_k ≤ 1`, `w_length ≤ 0.15`, and `Σ w = 1` (enforced as a heavily weighted extra row).

**What the terms do:**
- **σ_d** is the spread (standard deviation) of dataset *d*'s labels. Each dataset's errors are measured in its own units relative to that spread, so no dataset counts more just because its numbers are bigger.
- **b_d / σ_d** does the rest. A dataset whose labels barely follow the text (Amazon grades) gets a flat line, so a small *b_d*, and therefore little pull on the weights. A clean set pulls hard. If a line ever comes out flat or backward, its slope is clipped to ~0 and that dataset stops influencing the weights.
- **share_d** decides how much each dataset counts relative to the others: `share_d = n_d^(γ−1)`. At **γ = 0** every dataset counts equally, whatever its size. At **γ = 1** every text counts equally, which lets CLEAR's 3,735 passages dominate.

**γ is the only tuned setting.** It was chosen on the validation splits, by the mean over datasets of Spearman ρ (and of 2 × pairs right − 1 for the pair sets):

| γ | 0 (each dataset equal) | 0.25 | 0.5 | 1 (each text equal) |
|---|---:|---:|---:|---:|
| Mean validation quality | **0.712** | 0.656 | 0.657 | 0.691 |

**The constraints, and why:**
- **Every weight ≥ 0.02.** The score must reflect every kind of difficulty the tool measures. Without the floor the fit drops 10 of the 17 measures. The floors hold 18 × 0.02 = 36% of the weight.
- **Length ≤ 0.15.** Left free, length took 32% of the score. Most book-level labels reward length (picture books are short, the famously hard books are long), and passages can't push back because they're all the same length. At 32%, a 150-word passage lost ~30 points against any book, and an easy 80,000-word novel gained ~17 points just for its length. With the cap, the fit loses some validation quality (0.76 → 0.71, mostly on the book tiers).
- **The neural measures** (`readabert`, `readabert_p90`) were capped at 30% together in earlier versions. The joint fit doesn't enforce that cap; they get 15% between them.

## 7. Final weights

From `book_difficulty/weights.json` (`en.weights`):

| Component | Weight | | Component | Weight |
|---|---:|---|---|---:|
| `length` | **0.150** (cap) | | `zipf_cont` | 0.020 |
| `aoa_p90` | **0.134** | | `poly_3syl` | 0.020 |
| `bits` | **0.126** | | `prev_hard` | 0.020 |
| `abstract` | **0.111** | | `aoa` | 0.020 |
| `mtld` | **0.101** | | `sentence_len` | 0.020 |
| `readabert_p90` | **0.099** | | `depth` | 0.020 |
| `readabert` | 0.051 | | `noun_mods` | 0.020 |
| `sent_len_p90` | 0.028 | | `passive` | 0.020 |
| | | | `overlap` | 0.020 |
| | | | `conn` | 0.020 |

**Reading them:**
- **Six components carry most of the score:** late-learned words, surprise to the language model, abstract words, lexical variety, the hardest sentences by the neural model, and length.
- **Measures that overlap strongly with those share the floor,** for example average age of acquisition (with its 90th percentile) and the syntax measures (with the neural readability model).
- **A floor weight doesn't mean the measure is useless alone.** Average sentence length still ranks CLEAR passages at ρ 0.42 and Lexile at ρ 0.69 by itself. The joint fit simply found the same information elsewhere.

## 8. The 0–100 stretch

A weighted average of 18 components rarely reaches either end, because a text would need to be extreme on everything at once. So the final score is stretched with a straight line (`score.stretch`): the **1st percentile** of the weighted average over all 9,081 texts we have (6,913 labelled texts and 2,168 scored library books) maps to **2**, and the **99th percentile** maps to **98**. Values outside are clipped to 0 and 100.

- **The stretch is linear,** so it changes no order and no ratio of gaps. It only spreads the scores.
- **It's stored in `weights.json`** as `en.stretch.from` / `en.stretch.to`.

**What it looks like:** labelled texts have a median of **47** (middle half 33–59; 54 at 0, 11 at 100). Library books have a median of **75** (middle half 66–84; none at 0, 60 at 100). Books score higher than passages because the library is mostly adult classics, and because length adds up to 15 points.

**An earlier version anchored the stretch on two book tiers** (tier 1 → 5, tier 4 → 95). That pushed ~1,600 short passages to 0 and 91 long classics to 100, so it was replaced.

## 9. Results

**Test splits** (Spearman ρ between the score and the dataset's labels; pairs: share in the right order). The two older calibrations are scored on the same test texts:

| Test set | v7: 8 dimensions, CLEAR only | v8 step 1: components, CLEAR only | **v8: components, joint fit** |
|---|---:|---:|---:|
| CLEAR (989) | 0.782 | **0.796** | 0.758 |
| ELG (142) | **0.853** | 0.844 | 0.851 |
| OneStop (114) | 0.719 | 0.677 | **0.726** |
| Cambridge (66) | 0.882 | 0.870 | **0.892** |
| Amazon grade (108) | 0.305 | 0.298 | **0.379** |
| Book tiers (6) | 0.794 | 0.794 | **0.896** |
| Same-content pairs (4) | 75% | 75% | 75% |
| Translation ladders (4) | 75% | 75% | 50% |

**Outside check against Lexile and ATOS** (never used in training). Our score is converted to each scale with a straight line fitted 10-fold (two numbers; each book is converted by a line fitted without it), on prose books only:

| | Lexile (937 books): RMSE / MAE / ρ | ATOS (335 books): RMSE / MAE / ρ |
|---|---|---|
| v7: 8 dimensions | 199L / 141L / 0.63 | 1.65 / 1.18 / 0.60 |
| v8 step 1: components, CLEAR only | 205L / 147L / 0.59 | 1.71 / 1.24 / 0.56 |
| **v8: joint fit** | **199L** / 145L / **0.63** | **1.56** / **1.12** / **0.64** |
| Guessing the average (baseline) | 243L / 185L / – | 1.97 / 1.53 / – |

**Book tiers** (mean score, all 32 books): picture books 33.8, children's books 48.6, ordinary adult novels 65.2, famously hard 90.3.

**In short:** compared with v7, the joint fit is better on every whole-book test and on ATOS, about the same on Lexile, ELG and Cambridge, and somewhat worse on CLEAR passages (0.782 → 0.758). That's the expected trade once short passages no longer decide every weight. The book tiers and pair test sets are tiny (6 books, 4 + 4 pairs), so read those numbers loosely. The ladder result drops partly because two old verse translations are both clipped at 100 and count as a tie.

## 10. Known limitations

- **Few hand-checked book labels.** Whole books are 580 of the 6,913 labelled texts, and 541 of those are Amazon's noisy grade ranges. Only 39 books (tiers and McGuffey) plus 35 pairs were labelled by hand. Length's weight rests mostly on this data.
- **Categorical labels as single points.** Every "B2" passage gets the same target. Treating each level as a band (a range between learned boundaries) instead of a point would stop within-level spread from counting as error. It isn't implemented. A naive band loss lets the fit shrink the spread of all scores, so it needs a fixed noise scale, as in ordinal regression.
- **Passage-based anchors.** The 17 text measures are anchored on CLEAR passages, so some saturate on long, dense books. `readabert_p90` is at or near 100 for many classics.
- **Clipping at 100.** 60 library books sit at 100 and lose their order among themselves.
- **Tiny test sets** for the tiers, McGuffey (1 book) and pairs.
- **No Lexile/ATOS in training, by design.** The Lexile/ATOS estimators ([external-benchmark.md](external-benchmark.md)) are separate models, fitted *on* those values.

## 11. How v8 came about

| Step | Change | Effect |
|---|---|---|
| v7 | 17 measures averaged into 8 dimensions; dimension weights fitted on CLEAR; length fixed at 0.05 | CLEAR test ρ 0.782 |
| v8, step 1 | every measure its own weight, still fitted on CLEAR alone (`calibrate.py`, floor 0.02) | CLEAR ρ 0.796; all syntax measures fell to the floor, so worse on Lexile/ATOS |
| v8, step 2 | joint fit on all 7 datasets + pairs, learned lines, length fitted | better on books and ATOS; length took 32% |
| v8, step 3 | length capped at 15%; stretch from the 1st/99th percentiles of all texts | the current calibration |

`calibrate.py` still fits the English **anchors**, and on its own it would write CLEAR-only component weights. `joint.py` replaces those weights and adds the stretch.

## 12. Reproducing it

**Run, in order** (later steps reuse the caches of earlier ones):

```sh
uv run python -m book_difficulty.calibrate --lang en      # CLEAR: measures (cached) + anchors
uv run python -m book_difficulty.benchmark_en             # measures OneStop, Cambridge, ELG, book sets (cached)
uv run python -m book_difficulty.standard_ebooks run      # score the Standard Ebooks catalogue (for Amazon matches)
uv run python -m book_difficulty.amazon_levels            # Amazon Lexile / grade extract (needs meta_Books.jsonl)
uv run python -m book_difficulty.libby                    # Libby levels extract (needs the libby_records dump)
uv run python -m book_difficulty.gutenberg select         # Gutenberg books that have a published level
uv run python -m book_difficulty.gutenberg run --workers 5
uv run python -m book_difficulty.joint                    # fit, report, write weights.json, rescore every book
```

The data each step needs is described in [data.md](data.md). `joint --dry-run` fits and reports without writing `weights.json`.

**What `joint.py` writes:**

| File | Contents |
|---|---|
| `book_difficulty/weights.json` → `en.weights` | the 18 weights |
| `book_difficulty/weights.json` → `en.stretch` | the stretch anchors |
| `book_difficulty/weights.json` → `en.joint` | γ, the learned lines, validation and test results |
| `results/joint/report.json` | the same report |
| `results/joint/rows.csv` | one row per labelled text: dataset, split, id, title, label, label name, `target_score` (the label mapped to 0–100) and `score` |

**After it runs,** every saved English book is rescored from its stored raw measures (`calibrate.rescore_library`). It takes seconds, and nothing is re-read.
