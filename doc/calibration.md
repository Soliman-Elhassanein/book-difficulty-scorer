# Calibration

How the scorer's anchors and weights were fitted, how well the result predicts difficulty, and how both language scores do on independent benchmarks. Rerun the fit with `uv run python -m book_difficulty.calibrate`; it writes `book_difficulty/weights.json`. Rerun the benchmarks with `uv run python -m book_difficulty.benchmark_en` (English) and `uv run python -m book_difficulty.benchmark` (Arabic).

## Method

1. **Measure every text** with the same pipeline used on books (`book_difficulty/pipeline.py`). The measures are cached in `results/calibration/`.
2. **Set each measure's direction** from the research (`doc/research/difficulty-dimensions.md`), not from the corpus. For example, more surprise means harder, and more shared words between sentences means easier.
3. **Anchor each measure:** its 2nd percentile on Arabic (1st on English, so dense adult classics don't clamp flat at 100) maps to 0 and its 98th (99th on English) to 100, reversed when "easier" is the high end.
   - An earlier 10th/90th choice pushed too many classic novels to 100, so books stopped being told apart.
   - Length and Arabic `n95` depend on text length, so they're anchored on book-length texts instead (`EN_BOOK_ANCHORS` from 7 Gutenberg books for English `words` and reader-coverage `n95`; BAREC documents joined per source for Arabic).
   - Every measure is anchored, even one that barely moves with difficulty in the corpus. Nothing the tool measures is left out of the score.
4. **Fit the dimension weights** on the training split, with a standardized target and centred dimensions.
   - **Every dimension gets at least 5% of the book score.** You choose books by the one number, so it has to reflect every kind of difficulty, not only the ones this corpus happens to reward. `_floored_weights` fits this exactly (a non-negative least squares fit after giving every weight its 5% share).
   - **Neural readability is capped at 30%** and its share is fit separately via `_neural_blend` on an out-of-fold dev split, so the interpretable dimensions keep at least 70% of the score.
   - Length keeps a fixed weight of 0.05, because short passages can't fit it.
5. **Report results on a held-out split** that the fit never saw.

## English: CLEAR corpus (v6)

**Data:** 4,724 passages (about 170 words each) with teacher-based ease scores (`BT_easiness`). The target is the negative ease score. Split at random (`seed=7`): 3,735 to train (with an 80/20 inner dev split for fitting the neural blend share), 989 to test. Zero passages failed.

**Fitted weights:**

| Dimension | Weight | What feeds it |
|---|---|---|
| Word load | 0.25 | Kuperman AoA (mean & p90), Brysbaert abstractness (reverse concreteness) |
| Readability | 0.19 | ReadABERT (`tareknaous/readabert-en`) CEFR sentence level (mean & p90) |
| Predictability | 0.18 | `distilgpt2` bits of surprise per word |
| Syntax | 0.16 | Sentence length (mean & p90), parse depth, noun modifiers per noun, passive share |
| Vocabulary | 0.12 | Content-word Zipf rarity, 3+ syllable share, hard/low-prevalence content-word share |
| Variety | 0.05 | MTLD lexical diversity |
| Cohesion | 0.05 | Jaccard content-word overlap, linking words per 100 words |

**Results on the 989 held-out passages:** `r = 0.758`, `ρ = 0.778` (before in v5: `r = 0.595`, `ρ = 0.610`). Training is `r = 0.758`, `ρ = 0.774`, so it is not overfitted. Without the neural ReadABERT dimension, the six interpretable dimensions alone still reach `r = 0.746`, `ρ = 0.760`.

| Formula or single dimension, CLEAR test (`n = 989`) | r | ρ |
|---|---|---|
| **This scorer (v6)** | **0.758** | **0.778** |
| **This scorer, interpretable 6 dims only** | **0.746** | **0.760** |
| Readability dimension alone (`readabert`) | — | 0.708 |
| Word load dimension alone (`aoa`, `abstract`) | — | 0.660 |
| CAREC (Crossley et al.) | 0.606 | 0.606 |
| Vocabulary dimension alone (`zipf_cont`, `poly_3syl`, `prev_hard`) | — | 0.601 |
| Scorer before (v5) | 0.595 | 0.610 |
| New Dale–Chall | 0.590 | 0.631 |
| SMOG | 0.587 | 0.594 |
| CML2RI | −0.580 | −0.595 |
| Flesch Reading Ease | −0.568 | −0.579 |
| Flesch–Kincaid Grade | 0.532 | 0.563 |
| Syntax dimension alone | — | 0.524 |
| ARI | 0.498 | 0.534 |

**Genre bias eliminated:** in v5, `distilgpt2` alone pushed literary passages artificially higher than informational prose (`Info − Lit` standardized bias `−0.575 SD`). In v6, held-out accuracy holds on both genres (`Info r = 0.749`, `Lit r = 0.722`) with `Info − Lit` bias reduced to **`+0.012 SD`**.

**Measure directions on CLEAR training split (Spearman ρ with difficulty; 0 conflicts):**

| Measure | ρ | Note |
|---|---|---|
| ReadABERT p90 / mean | 0.689 / 0.675 | Sentence CEFR model |
| Kuperman AoA mean / p90 | 0.630 / 0.624 | Age words are typically learned |
| Content-word rarity (`zipf_cont`) | 0.527 | Mean negative Zipf frequency |
| Polysyllables (`poly_3syl`) | 0.465 | 3+ syllable word share |
| Parse depth | 0.440 | Mean tree depth |
| Hard-word prevalence (`prev_hard`) | 0.431 | Content words <90% known in Brysbaert |
| Noun modifiers (`noun_mods`) | 0.423 | Modifiers per noun |
| Sentence length mean / p90 | 0.415 / 0.388 | Long sentences (>150w sliced, not dropped) |
| Surprise per word (`bits`) | 0.407 | Clean `PERSON`-span replacement |
| Abstractness (`abstract`) | 0.394 | Reverse Brysbaert concreteness |
| Passive sentence rate (`passive`) | 0.350 | Passives per sentence |
| Linking words (`conn`) | −0.164 | More explicit connectives means easier |
| Sentence overlap (`overlap`) | −0.134 | Fixed from binary `+0.022` to Jaccard |
| MTLD | 0.095 | Lexical diversity |

**Book check:** on the 100 Project Gutenberg classics in [example-scores.md](example-scores.md) (v5 → v6):

- **Easiest classics:** *The Wonderful Wizard of Oz* (`37.1 → 38.4`), *Grimms’ Fairy Tales* (`42.6 → 41.0`), *The Yellow Wallpaper* (`40.0 → 41.7`), and *Metamorphosis* (`41.7 → 43.2`).
- **Philosophy & abstract works corrected:** *The Analects* rises out of the bottom spot (`36.8 → 50.3`), *The Republic* rises from light fiction levels to upper philosophy (`47.7 → 60.3`), *Meditations* rises (`58.5 → 67.9`), and *The Trial* moves cleanly above children's fiction (`37.2 → 44.6`).
- **Modernist prose and plays no longer collapse on syntax:** *Ulysses* (`59.7 → 62.7`, syntax `6 → 20`) and *The Complete Works of William Shakespeare* (`55.7 → 62.7`, syntax `5 → 16`) now rank above *Little Women* (`57.6 → 55.2`) and *The Wind in the Willows* (`59.6 → 56.8`).
- **Hardest classics:** *Don Quixote* (`72.1 → 68.5`), *Moby Dick* (`69.8 → 69.4`), *The Scarlet Letter* (`71.0 → 69.8`), *The Divine Comedy* (`70.9 → 73.2`), *The Canterbury Tales* (`70.5 → 73.7`), *Leviathan* (`74.2 → 76.9`), and *Beyond Good and Evil* (`73.6 → 77.0`, word load `83`).

## English benchmark

`book_difficulty/benchmark_en.py` tests the English scorer on four labelled sets (scoring the same measured texts under `weights-en-v5.json` vs v6):

| Set | What | Truth | Texts |
|---|---|---|---|
| `onestop` | [OneStopEnglishCorpus](https://github.com/nishkalavallabhi/OneStopEnglishCorpus) parallel news articles (clean `Int-Txt/Int-Txt` split) | Elementary / Intermediate / Advanced | 567 |
| `cambridge` | [UniversalCEFR Cambridge Exams](https://huggingface.co/datasets/UniversalCEFR/cambridge_exams_en) reading passages | CEFR A2–C2 | 331 |
| `elg` | [UniversalCEFR ELG](https://huggingface.co/datasets/UniversalCEFR/elg_cefr_en) multi-source texts (80+ words) | CEFR A1–C2 | 300 |
| `clear_test` | Held-out CLEAR split | `-BT_easiness` + `Info`/`Lit` bias | 989 |

**Results (pairs in order / Spearman ρ):**

| Set | Baseline: sentence length | Model before (v5) | Model now (v6) | v6 (no neural) |
|---|---|---|---|---|
| `onestop` (within article) | 97% / +0.95 | 99% / +0.98 | **99% / +0.98** | **99% / +0.99** |
| `onestop` (across all articles) | 79% / +0.60 | 84% / +0.69 | **86% / +0.73** | 86% / +0.72 |
| `cambridge` | 77% / +0.61 | 88% / +0.83 | **92% / +0.89** | 91% / +0.87 |
| `elg` | 80% / +0.72 | 86% / +0.83 | **88% / +0.87** | 87% / +0.85 |
| `clear_test` | 65% / +0.43 | 71% / +0.61 | **79% / +0.78** | 78% / +0.76 |

The full report is written to `results/benchmark/report-en.md` and per-text predictions to `results/benchmark/texts-en.csv`.

## Arabic: BAREC corpus (v8)

**Data:** 1,922 documents; target = mean sentence level on BAREC's 19-level scale (range 3–16.7). Clean prose calibration excludes non-prose/artifact sources (`ArabicMMLU`, `Quran`, `Hadith`, `Spacetoon Songs`, `WikiNews`, scriptures, poetry collections) to give `1,121` train and `135` clean test documents (`193` total test). Register uses CAMeL dialect ID + Classical-vs-MSA log-likelihood ratio (`max(dialect, classical)`), vocabulary uses unrounded content-word SAMER + hard/OOV share, and readability adds `CAMeL-Lab/readability-arabertv2-d3tok-reg` capped at `0.30`.

**Fitted weights:**

| Dimension | Weight | Notes |
|---|---|---|
| Readability | 0.30 | BAREC AraBERTv2-D3Tok sentence model (capped) |
| Syntax | 0.27 | ARASEG sentence length (mean & p90), Stanza parse depth |
| Vocabulary | 0.13 | SAMER mean level + hard/OOV word share (`>=3.5`) |
| Remaining 6 dimensions | 0.05 each | Variety, Cohesion (Jaccard), Predictability, Morphology, Tashkeel, Register |

**Results:** clean BAREC test (`n = 135`): `r = 0.897`, `ρ = 0.896`; full BAREC test (`n = 193`): `r = 0.681`, `ρ = 0.671`; 7 joined book-length test sources: `ρ = 0.429`.

**Where BAREC contradicts the research.** In raw BAREC, `overlap`, `conn`, `bits`, `ambig`, `dialect`, and `classical` still run negatively against level (`against_research_direction`), because BAREC mixes sources (short news/dialogue, voweled religious text, children's songs). They keep their research directions and the 5% minimum weight. Across graded Emarati school textbooks (grades 1–12), vowel marks fall and ambiguity rises sharply with grade.

## Arabic benchmark

`book_difficulty/benchmark.py` checks Arabic against six labelled sets (plus 28 matn/sharh/mukhtasar pairs without truth labels):

| Set | Texts | Baseline: sentence length | Model before (v7) | Model now (v8) | v8 (no neural) |
|---|---|---|---|---|---|
| `emarati` (grades 1–12) | 35 | 71% / +0.56 | 80% / +0.75 | **85% / +0.82** | 83% / +0.79 |
| `dares` (grades 1–12) | 68 | 71% / +0.55 | 82% / +0.79 | **86% / +0.86** | 80% / +0.77 |
| `gloss` (CEFR A1.1–B2) | 36 | 65% / +0.43 | 74% / +0.61 | **75% / +0.63** | 67% / +0.46 |
| `araeye` (Easy–Difficult) | 88 | 41% / −0.28 | 45% / −0.16 | 48% / −0.07 | 45% / −0.18 |
| `hindawi` (BAREC mean) | 40 | 75% / +0.72 | 79% / +0.72 | **83% / +0.85** | 82% / +0.82 |
| `classical` (within-science ladder) | 62 | 62% / +0.29 | 53% / −0.13 | 57% / +0.13 | 57% / +0.12 |

`benchmark.py` writes its report to `results/benchmark/report.md` and `results/benchmark/texts.csv`.

## Limits

- **Correlation level.** English `r = 0.76` on CLEAR (and `ρ = 0.87–0.98` on CEFR benchmarks) and Arabic `r = 0.90` on clean BAREC (`ρ = 0.82–0.86` on school/Hindawi benchmarks) sort books reliably into bands, while close scores still overlap slightly. That is why the "slightly harder" band is 10 points wide.
- **Reader adaptation.** CLEAR and BAREC reflect general readability and native schooling rather than one individual reader. The personal model (`8+` ratings in `reader.py`) adapts dimension weights to you.
- **Two languages, two scales.** English and Arabic scores are on separate scales, so the tool keeps a separate reader level per language.
- **Data licences.** CLEAR is CC BY-NC-SA 4.0 and BAREC is CC BY-SA 4.0. Brysbaert Concreteness / Prevalence and Kuperman AoA are distributed for non-commercial research use, ReadABERT is Apache-2.0, BAREC AraBERT is MIT, OneStopEnglish is CC BY-SA 4.0, UniversalCEFR datasets keep their source licences, SAMER is listed by NYU as research-only, and CAMeL CA/MSA frequency lists are CC BY-SA 4.0. Only the fitted numbers in `weights.json` are kept in git; downloaded corpora, lexicons, and benchmark caches stay in `data/`.
