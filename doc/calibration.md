# Calibration

How the scorer's anchors and weights were fitted, and how well the result predicts difficulty. Rerun it with `uv run python -m book_difficulty.calibrate`; it writes `book_difficulty/weights.json`.

## Method

1. **Measure every text** with the same pipeline used on books (`book_difficulty/pipeline.py`). The measures are cached in `data/calibration/`.
2. **Set each measure's direction** from the research (doc/research/difficulty-dimensions.md), not from the corpus. For example, more surprise means harder, and more shared words between sentences means easier.
3. **Drop measures that don't move with difficulty:** a measure is left out when its Spearman correlation with the target is under 0.05.
4. **Anchor each measure:** its 2nd percentile on the corpus maps to 0 and its 98th to 100 (reversed when "easier" is the high end).
   - An earlier 10th/90th choice pushed most classic novels to 100 on predictability, so books stopped being told apart.
   - Vocabulary size and length depend on text length, so they're anchored on book-length texts instead: 7 Gutenberg books for English, and BAREC documents joined per source for Arabic.
5. **Fit non-negative weights** for the dimensions on the training split, with a standardized target and centred dimensions (non-negative least squares).
   - A dimension whose data runs against its research direction gets weight 0. It is still shown on reports, marked "shown, not counted".
   - Length keeps a fixed weight of 0.05, because short passages can't fit it.
6. **Report results on a held-out split** that the fit never saw.

## English: CLEAR corpus

**Data:** 4,724 passages (about 170 words each) with teacher-based ease scores (`BT_easiness`). The target is the negative ease score. Split at random: 3,724 to train, 988 to test. 12 passages too short to score were left out.

**Fitted weights:**

| Dimension | Weight |
|---|---|
| Syntax | 0.41 |
| Predictability | 0.32 |
| Vocabulary | 0.18 |
| Cohesion | 0.10 |
| Variety | 0 |

**Results on the 988 held-out passages:** r = 0.606, ρ = 0.620. The same formula on the training passages gives r = 0.615, so it isn't overfitted.

| Single measure or formula, same test passages | r |
|---|---|
| **This scorer** | **0.606** |
| CAREC (Crossley et al.) | 0.606 |
| New Dale–Chall | 0.590 |
| SMOG | 0.586 |
| CML2RI | 0.579 |
| Flesch Reading Ease | 0.565 |
| Flesch–Kincaid Grade | 0.523 |
| ARI | 0.489 |
| our syntax dimension alone | 0.451 (ρ) |
| our predictability dimension alone | 0.451 (ρ) |
| our vocabulary dimension alone | 0.412 (ρ) |

The scorer matches the best research formula on CLEAR and beats Flesch–Kincaid by 0.08. Fine-tuned neural models do better on CLEAR, but they can't say *why* a text is hard, and the dimension breakdown is the point of this tool.

**Measure directions on CLEAR (Spearman ρ with difficulty):**

| Measure | ρ | Result |
|---|---|---|
| Parse depth | 0.435 | used |
| Surprise per word | 0.443 | used |
| Sentence length | 0.406 | used |
| Linking words | −0.167 | used; more of them means easier, as Coh-Metrix's "deep cohesion" predicts |
| MTLD | 0.093 | used, but its dimension (variety) got weight 0 |
| Sentence overlap | 0.022 | left out: no clear direction |

None of the directions conflicts with the research.

**Book check:** on 100 Gutenberg classics, the order is sensible:

- **Easiest:** The Wonderful Wizard of Oz, The Trial, Grimm's Fairy Tales, Alice.
- **Hardest:** Leviathan, Beyond Good and Evil, Don Quixote, The Canterbury Tales.

The full table is in [example-scores.md](example-scores.md).

## Arabic: BAREC corpus

**Data:** 1,922 documents. The target is the mean of each document's sentence levels on BAREC's 19-level scale (range 3–16.7). The document-level labels sit almost all at 12–17, because a document takes the level of its hardest sentence, so they make a weak target. Splits follow BAREC's own: 1,619 to train (train + dev), 192 to test. 111 documents too short to score were left out.

**Fitted weights:**

| Dimension | Weight |
|---|---|
| Syntax | 0.70 |
| Vocabulary | 0.14 |
| Register | 0.08 |
| Cohesion | 0.08 |
| Predictability | 0 |
| Tashkeel | 0 |
| Morphology | 0 |

**Results on the 192 held-out documents:** r = 0.664, ρ = 0.671. Training: r = 0.717.

**Book check:** held-out documents were joined per source into 7 book-length texts. Their scores rank ρ = 0.67 against the sources' mean level:

| Source | Mean BAREC level | Score | Words |
|---|---|---|---|
| Majed (children's magazine) | 9.3 | 28.1 | 8,778 |
| Emarati school curriculum | 10.3 | 28.1 | 15,530 |
| Kalima | 11.2 | 45.4 | 4,827 |
| Hindawi books | 11.8 | 40.3 | 17,565 |
| ReadMe++ | 12.3 | 52.2 | 3,193 |
| ArabicMMLU | 12.7 | 38.3 | 11,159 |
| Wikipedia | 12.8 | 50.7 | 7,890 |

A real classical book, *Kalila wa Dimna* (Ibn al-Muqaffa', 46k words from Arabic Wikisource), scores **41**. Its chapter scores range from 34 to 48. It is 5% voweled and 0% dialect.

**Where BAREC contradicts the research, and why the research wins.** Four measures run against their research direction in BAREC:

| Measure | ρ in BAREC | Why |
|---|---|---|
| Unvoweled ambiguity (tashkeel) | −0.21 | BAREC's fully voweled texts are the Quran and pre-Islamic poetry, which are hard. So vowels mark "classical" there, not "reading aid". |
| Surprise per word | −0.27 | Children's songs and dialect surprise a language model trained on news, so they look "dense". |
| Dialect share | −0.15 | BAREC's dialect text is children's songs. For an MSA-trained learner, dialect is harder. |
| Sentence overlap | +0.41 | Most likely because longer sentences share more words. |

Weights learned from these quirks would rank Classical Arabic as easy and voweled learner books as hard. So these measures keep their research direction, and the fit gives predictability and tashkeel no weight. They are still shown on Arabic reports. To give them weight, the tool needs Arabic data where vowels and dialect aren't tied to genre: for example, the same texts with and without tashkeel, rated by learners.

Morphology (clitics per word, broken plurals) moves the right way but only weakly (ρ = 0.11 and 0.16). Once syntax and vocabulary are in, it adds nothing, so its weight is 0.

## Limits

- **Correlation level.** English 0.61 and Arabic 0.66 on held-out data means the scores sort texts well into bands, but two books a few points apart may not differ much in practice. That is why the "slightly harder" band is 10 points wide.
- **Scale.** The CLEAR scale reflects US school grades 3–12 and native readers, and BAREC reflects Arab-world schooling. Neither is built for adult learners. The personal model (8+ ratings) is what adapts the weights to you.
- **Two languages, two scales.** An English score and an Arabic score are not on the same scale, so the tool keeps a separate level for each language.
- **Data licences.** The CLEAR data is CC BY-NC-SA 4.0 and BAREC is CC BY-SA 4.0. Only the fitted numbers in `weights.json` are kept in the repository; the downloaded corpora stay in `data/` (gitignored).
