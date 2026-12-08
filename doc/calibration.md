# Calibration

How the scorer's anchors and weights were fitted, how well the result predicts difficulty, and how both language scores do on independent benchmarks. Rerun the fit with `uv run python -m book_difficulty.calibrate`; it writes `book_difficulty/weights.json`.

> **English since v8:** `calibrate.py` still fits the English **anchors** (each measure's 0 and 100, from CLEAR), but the English **weights** are now trained by `joint.py` on all labelled datasets together, one weight per measure, with length fitted and a final 0–100 stretch. That's documented in [training.md](training.md). The English CLEAR section below describes v7, the last CLEAR-only calibration, which is kept for history and comparison. The Arabic calibration is unchanged. Rerun the benchmarks with `uv run python -m book_difficulty.benchmark_en` (English) and `uv run python -m book_difficulty.benchmark` (Arabic).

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

## English: CLEAR corpus (v7, CLEAR-only; superseded by v8)

Under v8 the held-out CLEAR result is ρ 0.758 (v7: 0.782): the joint fit gives up a little on passages to do better on whole books. See [training.md § 9](training.md#9-results).

**Data:** 4,724 passages (about 170 words each) with teacher-based ease scores (`BT_easiness`). The target is the negative ease score. Split at random (`seed=7`): 3,735 to train (with an 80/20 inner dev split for fitting the neural blend share), 989 to test. Zero passages failed.

**Fitted weights:**

| Dimension | Weight | What feeds it |
|---|---|---|
| Word load | 0.23 | Kuperman AoA (mean & p90), Brysbaert abstractness (reverse concreteness) |
| Readability | 0.19 | ReadABERT (`tareknaous/readabert-en`) CEFR sentence level (mean & p90) |
| Predictability | 0.18 | `EleutherAI/pythia-410m` bits of surprise per word (v6: `distilgpt2`) |
| Syntax | 0.17 | Sentence length (mean & p90), parse depth, noun modifiers per noun, passive share |
| Vocabulary | 0.14 | Content-word Zipf rarity, 3+ syllable share, hard/low-prevalence content-word share |
| Variety | 0.05 | MTLD lexical diversity |
| Cohesion | 0.05 | Jaccard content-word overlap, linking words per 100 words |

**Results on the 989 held-out passages:** `r = 0.763`, `ρ = 0.782` (v6: `r = 0.758`, `ρ = 0.778`; v5: `r = 0.595`, `ρ = 0.610`). Training is `r = 0.763`, `ρ = 0.777`, so it is not overfitted. Without the neural ReadABERT dimension, the six interpretable dimensions alone still reach `r = 0.750`, `ρ = 0.765`.

**v7: a better language model for predictability.** `distilgpt2`, trained on web text, found plain children's stories surprising: a 1,154-word children's story scored 30, level with adult romance novels, mostly from predictability. Five models were compared on every benchmark set with only predictability swapped (`results/benchmark/lm-comparison/`): `distilgpt2`, `EleutherAI/pythia-410m`, `HuggingFaceTB/SmolLM2-360M`, `Qwen/Qwen2.5-0.5B` and `allenai/OLMo-2-0425-1B`. Pythia-410M (trained on The Pile, which includes Project Gutenberg) was the only one at least as good as `distilgpt2` on every set and the best on CLEAR (predictability alone `ρ = 0.47` vs `0.44`); the 1B model was the worst on short exam passages (`ρ = 0.19` on Cambridge, `0.11` on ELG), because a large model finds nearly all text predictable. With Pythia the children's story drops to about 27, and picture and children's books drop 2 points while the hardest books stay put. Pythia runs in half precision on the GPU (about 0.8 GB per worker).

| Formula or single dimension, CLEAR test (`n = 989`) | r | ρ |
|---|---|---|
| **This scorer (v7)** | **0.763** | **0.782** |
| **This scorer, interpretable 6 dims only** | **0.750** | **0.765** |
| Scorer v6 (`distilgpt2`) | 0.758 | 0.778 |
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

**Genre bias eliminated:** in v5, `distilgpt2` alone pushed literary passages artificially higher than informational prose (`Info − Lit` standardized bias `−0.575 SD`). In v7, held-out accuracy holds on both genres (`Info r = 0.746`, `Lit r = 0.733`) with an `Info − Lit` bias of **`+0.046 SD`** (v6: `+0.012`).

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
| Surprise per word (`bits`) | 0.437 | Pythia-410M, clean `PERSON`-span replacement (v6 `distilgpt2`: 0.407) |
| Abstractness (`abstract`) | 0.394 | Reverse Brysbaert concreteness |
| Passive sentence rate (`passive`) | 0.350 | Passives per sentence |
| Linking words (`conn`) | −0.164 | More explicit connectives means easier |
| Sentence overlap (`overlap`) | −0.134 | Fixed from binary `+0.022` to Jaccard |
| MTLD | 0.095 | Lexical diversity |

**Book check, v6 → v7:** the 100 classics in [example-scores.md](example-scores.md) drop 1.4 points on average, most where `distilgpt2` found plain dialogue surprising: *The Importance of Being Earnest* (`47.2 → 42.6`), *Pygmalion* (`48.1 → 44.2`), *Alice's Adventures in Wonderland* (`44.4 → 41.0`), *Through the Looking-Glass* (`46.6 → 43.0`). Dense prose holds or rises slightly: Kafka's *The Trial* (`44.6 → 45.2`), *Beyond Good and Evil* (`77.0 → 77.7`). The easiest is still *The Wonderful Wizard of Oz* (`36.7`).

**Book check, v5 → v6:**

- **Easiest classics:** *The Wonderful Wizard of Oz* (`37.1 → 38.4`), *Grimms’ Fairy Tales* (`42.6 → 41.0`), *The Yellow Wallpaper* (`40.0 → 41.7`), and *Metamorphosis* (`41.7 → 43.2`).
- **Philosophy & abstract works corrected:** *The Analects* rises out of the bottom spot (`36.8 → 50.3`), *The Republic* rises from light fiction levels to upper philosophy (`47.7 → 60.3`), *Meditations* rises (`58.5 → 67.9`), and *The Trial* moves cleanly above children's fiction (`37.2 → 44.6`).
- **Modernist prose and plays no longer collapse on syntax:** *Ulysses* (`59.7 → 62.7`, syntax `6 → 20`) and *The Complete Works of William Shakespeare* (`55.7 → 62.7`, syntax `5 → 16`) now rank above *Little Women* (`57.6 → 55.2`) and *The Wind in the Willows* (`59.6 → 56.8`).
- **Hardest classics:** *Don Quixote* (`72.1 → 68.5`), *Moby Dick* (`69.8 → 69.4`), *The Scarlet Letter* (`71.0 → 69.8`), *The Divine Comedy* (`70.9 → 73.2`), *The Canterbury Tales* (`70.5 → 73.7`), *Leviathan* (`74.2 → 76.9`), and *Beyond Good and Evil* (`73.6 → 77.0`, word load `83`).

## English benchmark

`book_difficulty/benchmark_en.py` tests the English scorer on eight labelled sets:

| Set | What | Truth | Texts |
|---|---|---|---|
| `onestop` | [OneStopEnglishCorpus](https://github.com/nishkalavallabhi/OneStopEnglishCorpus) parallel news articles (clean `Int-Txt/Int-Txt` split) | Elementary / Intermediate / Advanced | 567 |
| `cambridge` | [UniversalCEFR Cambridge Exams](https://huggingface.co/datasets/UniversalCEFR/cambridge_exams_en) reading passages | CEFR A2–C2 | 331 |
| `elg` | [UniversalCEFR ELG](https://huggingface.co/datasets/UniversalCEFR/elg_cefr_en) multi-source texts (80+ words) | CEFR A1–C2 | 300 |
| `clear_test` | Held-out CLEAR split | `-BT_easiness` + `Info`/`Lit` bias | 989 |
| `books` | Well-known whole books from Project Gutenberg | 4 tiers: picture books and first readers, children's books, ordinary adult novels, famously hard | 32 |
| `mcguffey` | The McGuffey Eclectic Readers, a graded 19th-century school series | Primer to Sixth Reader | 7 |
| `versions` | Same content, two versions: an original vs its children's retelling, or 17th/18th-century verse translations vs modern prose | which version is harder, fixed in `VERSION_PAIRS` before scoring; confidence A (21 pairs) or B (2) | 35 |
| `ladders` | Every English translation we have of the *Iliad*, *Odyssey*, *Divine Comedy* and *Aeneid* | expected order, a matter of taste (confidence C): reported, not judged | 16 |

**Results (pairs in order / Spearman ρ):**

| Set | Baseline: sentence length | v5 | v6 | v7 | **v8 (now)**¹ | v8 without length |
|---|---|---|---|---|---|---|
| `onestop` (within article) | 97% / +0.95 | 99% / +0.98 | 99% / +0.98 | 99% / +0.98 | **99% / +0.98** | 99% / +0.98 |
| `onestop` (across all articles) | 79% / +0.60 | 84% / +0.69 | 86% / +0.73 | 86% / +0.73 | **80% / +0.72** | 78% / +0.64 |
| `cambridge` | 77% / +0.61 | 88% / +0.83 | 92% / +0.89 | 91% / +0.88 | **92% / +0.89** | 92% / +0.89 |
| `elg` | 80% / +0.72 | 86% / +0.83 | 88% / +0.87 | 88% / +0.86 | **88% / +0.86** | 88% / +0.86 |
| `clear_test` | 65% / +0.43 | 71% / +0.61 | 79% / +0.78 | 79% / +0.78 | **78% / +0.76** | 78% / +0.76 |
| `books` | 65% / +0.35 | — | 84% / +0.74 | 85% / +0.76 | **92% / +0.86** | 84% / +0.72 |
| `mcguffey` | 100% / +1.00 | — | 95% / +0.96 | 95% / +0.96 | **95% / +0.96** | 95% / +0.96 |
| `versions` (pairs) | 43% | — | — | 91% | **91%** | 83% |
| `ladders` (C, not judged) | 27% / −0.68 | — | — | 81% / +0.75 | **81% / +0.73** | 85% / +0.77 |

¹ v8 is **trained on 60–80% of these sets** (all but `clear_test`, whose 989 passages are CLEAR's held-out split), so its numbers on `onestop`, `cambridge`, `elg`, `books`, `mcguffey`, `versions` and `ladders` include training texts and flatter it. The held-out results, on each set's 20% test split, are in [training.md § 9](training.md#9-results). "Without length" scores each text with the length component left out.

**Same-content pairs (v7):** 19 of 21 confidence-A pairs in the right order, mean gap +10.7 points; both B pairs right (+8.5). The 8 editions where editors' footnotes made up 2–24% of the file have those notes dropped first. The size of the gap follows how far the retelling simplifies the language: the "Told to the Children" series for young children drops 18–39 points (*Faerie Queene* 76.3 → 37.7, *Le Morte d'Arthur* 58.4 → 36.8, *Robinson Crusoe* 57.0 → 39.4), while retellings for older readers that keep an archaic style drop only 2–4 (Gilbert, Clay and Cutler's Arthur; Lamb's *Tales from Shakespeare*, a near tie at 61.2 vs 62.9). The two misses are H. L. Havell's *Stories from the Iliad* and *Stories from the Odyssey* (60.2 and 58.0), which score above Samuel Butler's deliberately plain prose translations (58.8 and 54.8). Havell writes in elevated heroic style ("If they abide here till to-morrow… Then shall Diomede… pay the price"), so his versions are shorter but not plainer; the label, fixed before scoring, was too confident. Old verse translations score 12–18 points above Butler's prose (Chapman and Pope, *Iliad* and *Odyssey*). Sentence length alone gets the pairs wrong more often than right (43%): retellings for children still use long sentences.
**Book tiers (v7 mean score):** picture books and first readers 36.0, children's books 38.9, ordinary adult novels 46.2, famously hard 67.2 (v6: 38.0, 40.4, 48.1, 67.5). The hardest end is right: *Paradise Lost* 78.5, *Sartor Resartus* 77.8, *The Anatomy of Melancholy* 77.6, *The Faerie Queene* 76.3, *Critique of Pure Reason* 74.5. Known blind spots, where difficulty lies in content or storytelling rather than words and sentences: Hemingway (*A Farewell to Arms* 31.2, below most children's books), *The Sound and the Fury* (37.1) and *Tender Buttons* (54.6). Picture books and children's books are only 3 points apart; Beatrix Potter's *Squirrel Nutkin* (44.4) uses genuinely adult words.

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

- **English v8.** The English figures in this list are v7's; v8's are in [training.md](training.md).
- **Correlation level.** English `r = 0.76` on CLEAR (and `ρ = 0.87–0.98` on CEFR benchmarks) and Arabic `r = 0.90` on clean BAREC (`ρ = 0.82–0.86` on school/Hindawi benchmarks) sort books reliably into bands, while close scores still overlap slightly. That is why the "slightly harder" band is 10 points wide.
- **Reader adaptation.** CLEAR and BAREC reflect general readability and native schooling rather than one individual reader. The personal model (`8+` ratings in `reader.py`) adapts dimension weights to you.
- **Two languages, two scales.** English and Arabic scores are on separate scales, so the tool keeps a separate reader level per language.
- **Data licences.** CLEAR is CC BY-NC-SA 4.0 and BAREC is CC BY-SA 4.0. Brysbaert Concreteness / Prevalence and Kuperman AoA are distributed for non-commercial research use, ReadABERT is Apache-2.0, BAREC AraBERT is MIT, OneStopEnglish is CC BY-SA 4.0, UniversalCEFR datasets keep their source licences, SAMER is listed by NYU as research-only, and CAMeL CA/MSA frequency lists are CC BY-SA 4.0. Only the fitted numbers in `weights.json` are kept in git; downloaded corpora, lexicons, and benchmark caches stay in `data/`.
