# Calibration

How the scorer's anchors and weights were fitted, how well the result predicts difficulty, and how the Arabic score does on an independent benchmark. Rerun the fit with `uv run python -m book_difficulty.calibrate`; it writes `book_difficulty/weights.json`. Rerun the benchmark with `uv run python -m book_difficulty.benchmark`.

## Method

1. **Measure every text** with the same pipeline used on books (`book_difficulty/pipeline.py`). The measures are cached in `data/calibration/`.
2. **Set each measure's direction** from the research (doc/research/difficulty-dimensions.md), not from the corpus. For example, more surprise means harder, and more shared words between sentences means easier.
3. **Anchor each measure:** its 2nd percentile on the corpus maps to 0 and its 98th to 100 (reversed when "easier" is the high end).
   - An earlier 10th/90th choice pushed most classic novels to 100 on predictability, so books stopped being told apart.
   - Vocabulary size and length depend on text length, so they're anchored on book-length texts instead: 7 Gutenberg books for English, and BAREC documents joined per source for Arabic.
   - Every measure is anchored, even one that barely moves with difficulty in the corpus. Nothing the tool measures is left out of the score.
4. **Fit the dimension weights** on the training split, with a standardized target and centred dimensions.
   - **Every dimension gets at least 5% of the book score.** You choose books by the one number, so it has to reflect every kind of difficulty, not only the ones this corpus happens to reward. `_floored_weights` fits this exactly (a non-negative least squares fit after giving every weight its 5% share).
   - Length keeps a fixed weight of 0.05, because short passages can't fit it.
5. **Report results on a held-out split** that the fit never saw.

## English: CLEAR corpus

**Data:** 4,724 passages (about 170 words each) with teacher-based ease scores (`BT_easiness`). The target is the negative ease score. Split at random: 3,724 to train, 988 to test. 12 passages too short to score were left out.

**Fitted weights:**

| Dimension | Weight | Before the 5% floor |
|---|---|---|
| Syntax | 0.42 | 0.41 |
| Predictability | 0.29 | 0.32 |
| Vocabulary | 0.19 | 0.18 |
| Variety | 0.05 | 0 |
| Cohesion | 0.05 | 0.10 |

**Results on the 988 held-out passages:** r = 0.595, ρ = 0.610 (r = 0.606 before the floor). The same formula on the training passages gives r = 0.598, so it isn't overfitted.

| Single measure or formula, same test passages | r |
|---|---|
| CAREC (Crossley et al.) | 0.606 |
| **This scorer** | **0.595** |
| New Dale–Chall | 0.590 |
| SMOG | 0.586 |
| CML2RI | 0.579 |
| Flesch Reading Ease | 0.565 |
| Flesch–Kincaid Grade | 0.523 |
| ARI | 0.489 |
| our syntax dimension alone | 0.451 (ρ) |
| our predictability dimension alone | 0.451 (ρ) |
| our vocabulary dimension alone | 0.412 (ρ) |

Counting every dimension costs 0.011 of accuracy. The scorer still beats every classic formula except CAREC, and Flesch–Kincaid by 0.07. Fine-tuned neural models do better on CLEAR, but they can't say *why* a text is hard, and the dimension breakdown is the point of this tool.

**Measure directions on CLEAR (Spearman ρ with difficulty):**

| Measure | ρ | Note |
|---|---|---|
| Parse depth | 0.435 | |
| Surprise per word | 0.443 | |
| Sentence length | 0.406 | |
| Linking words | −0.167 | more of them means easier, as Coh-Metrix's "deep cohesion" predicts |
| MTLD | 0.093 | weak, but counts through Variety |
| Sentence overlap | 0.022 | no clear direction in CLEAR; kept in its research direction |

**Book check:** on 100 Gutenberg classics, the order is sensible:

- **Easiest:** The Analects, The Wonderful Wizard of Oz, The Trial, The Yellow Wallpaper.
- **Hardest:** Leviathan, Beyond Good and Evil, Don Quixote, The Canterbury Tales.

The full table is in [example-scores.md](example-scores.md).

## Arabic: BAREC corpus

**Data:** 1,922 documents. The target is the mean of each document's sentence levels on BAREC's 19-level scale (range 3–16.7). The document-level labels sit almost all at 12–17, because a document takes the level of its hardest sentence, so they make a weak target. Splits follow BAREC's own: 1,619 to train (train + dev), 192 to test. 111 documents too short to score were left out.

**Vocabulary is the SAMER level of the words, not their frequency.** The SAMER readability lexicon (Al Khalil, Habash & Jiang 2020) rates 26,000 lemmas from 1 to 5, judged by three language professionals. wordfreq ranks barely track Arabic difficulty, while SAMER levels do:

| Vocabulary measure | ρ with BAREC level | same, sentence length held fixed | ρ with school grade (Emarati books) |
|---|---|---|---|
| wordfreq 95% coverage rank (before) | 0.07 | 0.11 | 0.02 |
| **SAMER mean level (now)** | **0.65** | **0.56** | **0.60** |

Arabic n95 is still worked out, for coverage and your vocabulary size, but no longer scores vocabulary.

**Fitted weights:**

| Dimension | Weight | Before |
|---|---|---|
| Syntax | 0.43 | 0.70 |
| Vocabulary | 0.27 | 0.14 |
| Variety | 0.05 | (not scored) |
| Cohesion | 0.05 | 0.08 |
| Predictability | 0.05 | 0 |
| Morphology | 0.05 | 0 |
| Tashkeel | 0.05 | 0 |
| Register | 0.05 | 0.08 |

**Results on the 192 held-out documents:** r = 0.706, ρ = 0.728 (before: r = 0.664, ρ = 0.671). Training: r = 0.729.

**Book check:** held-out documents were joined per source into 7 book-length texts. Their scores rank ρ = 0.68 against the sources' mean level:

| Source | Mean BAREC level | Score | Words |
|---|---|---|---|
| Majed (children's magazine) | 9.3 | 35.2 | 8,778 |
| Emarati school curriculum | 10.3 | 39.0 | 15,530 |
| Kalima | 11.2 | 51.0 | 4,827 |
| Hindawi books | 11.8 | 48.5 | 17,565 |
| ReadMe++ | 12.3 | 59.0 | 3,193 |
| ArabicMMLU | 12.7 | 47.7 | 11,159 |
| Wikipedia | 12.8 | 57.8 | 7,890 |

**Where BAREC contradicts the research.** Several measures run against their research direction in BAREC (Spearman ρ with level):

| Measure | ρ in BAREC | Why |
|---|---|---|
| Unvoweled ambiguity (tashkeel) | −0.21 | BAREC's vowel marks follow the source, not the level: the Quran, Hadith, Bible translations and WikiNews are about 80% voweled and rated high. |
| Surprise per word | −0.27 | Children's songs and short dialogue surprise a news-trained language model more than long formal prose. |
| Dialect share | −0.15 | BAREC's dialect text is children's songs. For an MSA-trained learner, dialect is harder. |
| Sentence overlap | +0.41 | Most likely because longer sentences share more words. |
| MTLD, linking words | about 0 | no clear direction |

Dropping the Quran, poetry, scripture, songs and WikiNews from BAREC does not turn these around (tashkeel −0.15, surprise −0.25 on the remaining 1,599 documents), so a cleaner refit on BAREC alone can't fix them. These measures keep their research direction and the 5% minimum weight. Where vowel marks *do* follow reading level, the research direction holds: across the Emarati school books, grades 1–12, vowel marks fall (ρ −0.76) and unresolved ambiguity rises (ρ +0.79) with the grade.

## Arabic benchmark

`book_difficulty/benchmark.py` checks whether the Arabic score ranks texts the way people and school grades do, on five labelled sets. It measures each text once, then scores the same measures under two calibrations, so "before" and "after" are compared on identical input.

| Set | What | Label | Texts |
|---|---|---|---|
| emarati | UAE school textbooks, BAREC documents joined per book | grade 1–12 | 35 |
| dares | Saudi school passages ([DARES 2.0](https://github.com/ArabicNLP-UK/DARES-Readability-Dataset)), joined per subject and grade | grade 1–12 | 68 |
| gloss | MSA reading passages for adult learners ([DLIFLC GLOSS via Khallaf & Sharoff](https://github.com/Nouran-Khallaf/Arabic-Readability-Corpus)) | CEFR A1.1–B2 | 36 |
| araeye | excerpts from 92 MSA and Classical books ([AraEyebility](https://doi.org/10.7910/DVN/P5WPNS)) | Easy / Medium / Difficult | 88 |
| hindawi | whole Hindawi books ([Arabic E-Book Corpus](https://huggingface.co/datasets/mohres/The_Arabic_E-Book_Corpus)), first 12,000 words | BAREC's mean level for that book | 40 |
| classical | classical books in 13 sciences ([OpenITI](https://openiti.org/)), six 2,000-word stretches each; compared only within a science | step on the traditional study ladder (nahw: Qatr al-Nada, Shudhur, the Alfiyya, Mughni) | 62 |

Only emarati and hindawi share texts with the BAREC calibration data, and their labels (school grade, a whole book's level) are not what the weights were fitted to.

**Results.** The truth is each text's human label; the model is the book score. *Pairs in order* is the share of text pairs with different truth labels that the model ranks the same way (50% is a coin toss, 100% perfect); ρ is Spearman's rank correlation. The baseline is sentence length alone, the core of the classic readability formulas.

| Set | Baseline: sentence length | Model before (0.70 syntax, wordfreq vocabulary, zero weights) | Model now (SAMER vocabulary, every dimension ≥ 5%) |
|---|---|---|---|
| emarati | 73% / 0.60 | 78% / 0.73 | **80% / 0.75** |
| dares | 72% / 0.58 | 74% / 0.63 | **80% / 0.75** |
| gloss | 56% / 0.22 | 64% / 0.33 | **66% / 0.39** |
| araeye | 45% / −0.15 | 45% / −0.13 | 43% / −0.20 |
| hindawi | 71% / 0.58 | 69% / 0.59 | **77% / 0.73** |
| classical | 58% / 0.32 | 57% / 0.34 | 58% / 0.26 |

The benchmark also writes `data/benchmark/report.md`, with the model's mean score at each truth level (it should climb as the level rises), and `data/benchmark/texts.csv`, with every text's truth label and scores.

**What the benchmark shows:**

- **Four of five sets improve,** most on separate school passages (DARES) and whole books (Hindawi).
- **The adult-learner set is still the weakest.** Mean scores climb from A1.1 (42) to B1.1 (73), then fall: B1.2 texts average 69 and B2 66. On GLOSS, the SAMER level alone reaches ρ 0.75, but the book score only 0.39, because GLOSS difficulty barely follows sentence length (ρ 0.22), and syntax still carries 0.43 of the weight. BAREC is native-speaker schooling; adult learners find words harder and long sentences relatively less so. Fitting the weights on learner data as well as BAREC is the next step; GLOSS should then move to a held-out role.
- **Classical books: barely better than a coin toss (58%), the same as sentence length alone.** The ladders and their sources are in `book_difficulty/classical_benchmark.json` and [research/raw/classical-ladders-glm.md](research/raw/classical-ladders-glm.md). Two causes:
  - **Sentence splitting breaks on classical layout.** Unpunctuated prose and verse written as one line run to the 80-word cap (*Nukhbat al-Fikar* 66.9 words per "sentence", the *Bayquniyya* 67.8), while verse set one half-line per line (the *Alfiyya*, 4.7) and short hadith reports (*Umdat al-Ahkam*, 6.2) look like very short sentences. Syntax carries 0.43 of the weight, so layout decides much of the score. A punctuation-free sentence splitter (ARASEG, see [research/raw/arabic-methods-glm.md](research/raw/arabic-methods-glm.md)) is the fix.
  - **A ladder orders books by the knowledge they assume, not only by how hard they read.** Compressed matns (*Akhsar al-Mukhtasarat*, *Matn Abi Shuja'*) score high and the large works later on the ladder (*al-Insaf*, *Rawdat al-Talibin*) lower; hadith collections (*Bulugh al-Maram*, a step-3 book) read simply but assume fiqh knowledge. The score has no dimension for technical-term load.
- **Matn vs sharh (28 same-content pairs, no truth):** the sharh scores easier in 9 of 21 pairs. It does when the matn is a compressed handbook (*Nukhba* 70 → *Nuzhat al-Nazar* 40; *Abu Shuja'* 67 → *Fath al-Qarib* 45) and not when the base is a hadith collection (*Bulugh al-Maram* 28 → *Subul al-Salam* 65).
- **AraEyebility runs backwards and is unexplained.** Texts its readers rated difficult score lowest (49.5, against 60.9 for easy). Almost no measure tracks its labels (sentence length −0.15, parse depth −0.22; SAMER 0.40 on its MSA texts only). Its labels may reflect something other than what the school and learner sets measure. It is reported, not tuned to.

## Limits

- **Correlation level.** English 0.60 and Arabic 0.71 on held-out data means the scores sort texts well into bands, but two books a few points apart may not differ much in practice. That is why the "slightly harder" band is 10 points wide.
- **Scale.** The CLEAR scale reflects US school grades 3–12 and native readers, and BAREC reflects Arab-world schooling. Neither is built for adult learners. The personal model (8+ ratings) is what adapts the weights to you.
- **Two languages, two scales.** An English score and an Arabic score are not on the same scale, so the tool keeps a separate level for each language.
- **Data licences.** The CLEAR data is CC BY-NC-SA 4.0 and BAREC is CC BY-SA 4.0. The SAMER lexicon's repo is MIT-licensed, but NYU lists it as research-only. Only the fitted numbers in `weights.json` are kept in the repository; the downloaded corpora, the lexicon and the benchmark sources stay in `data/` (gitignored).
