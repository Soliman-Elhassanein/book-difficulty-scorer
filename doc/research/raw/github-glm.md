# GitHub Source Survey: Open-Source Readability & Text-Complexity Tools (English + Arabic)

**Source:** GitHub repositories and open-source libraries. All URLs verified working via web search on 2026-12-05. This report covers what each tool computes, which language(s) it supports, how well it predicts difficulty (where stated by the project or its paper), and how maintained it is. Its purpose is to identify which **dimensions of text difficulty** the open-source ecosystem already measures, and which gaps remain for an English/Arabic book-level scorer.

## 1. Multi-formula "classic readability" libraries

### textstat — https://github.com/textstat/textstat
Python package to calculate readability, complexity, and grade level from text. The de facto standard formula library.
- **What it computes (dimensions: surface/syntax proxies — sentence length, word length, syllable counts, word familiarity):** Flesch Reading Ease, Flesch-Kincaid Grade, SMOG, Gunning Fog, Automated Readability Index (ARI), Coleman-Liau, Dale-Chall and New Dale-Chall (uses the Dale-Chall easy-word list for the *word familiarity / vocabulary* dimension), Linsear Write, Spache, RIX, LIX, `difficult_words()` (long/polysyllabic word counting — vocabulary proxy), plus `text_standard` (consensus grade level), syllable/polysyllable counts, and language-specific formulas (Fernández Huerta, Szigriszt-Pazos, Gulpease for Italian/Spanish, etc.).
- **Arabic support:** yes — the `osman()` function implements the **Osman Arabic Readability Metric** (El-Haj & Rayson, LREC 2016), an Arabic adaptation of Flesch/Fog that adds a "Faseeh" (Arabic fluency/complexity) factor, and estimates syllables when tashkeel is absent (see section 4).
- **Languages:** English by default; other languages selectable via `lang=` for syllable calculation (uses Pyphen; CMUdict for en_US); Arabic via the Osman formula.
- **Evidence:** classic formulas carry decades of English validation (grade-level norming), but no built-in validation is provided for Arabic beyond the underlying Osman paper.
- **Maintenance:** very active — 502 commits, latest commit Oct 26, 2026; Python 3.8 support dropped in 2025.

### py-readability-metrics — https://github.com/cdimascio/py-readability-metrics
- **What it computes:** Flesch-Kincaid Grade, Flesch Reading Ease, Gunning Fog, ARI, Dale-Chall, SMOG, Spache, Coleman-Liau, Linsear Write, and LIX (per its README). Same dimensions as textstat: sentence length, word length/syllables, familiar-word lists.
- **Languages:** English only.
- **Evidence:** none beyond the formulas' original norming; no new validation.
- **Maintenance:** PyPI release 1.4.5; Snyk flags it as having no new releases in a long time (https://security.snyk.io/package/pip/py-readability-metrics). Functional but dormant.

### andreasvc/readability — https://github.com/andreasvc/readability
NLTK-era implementation of traditional formulas "based on simple surface characteristics" (its own words), modeled on the UNIX `style(1)` command.
- **What it computes:** classic linear-regression formulas over words/syllables/sentences, including Dale-Chall with the original word list; sentence length and word-type distributions. Syllabification is heuristic.
- **Languages:** English, German, Dutch. **No Arabic.** The README explicitly warns the formula scales are only meaningful for English.
- **Evidence:** none added beyond original formulas.
- **Maintenance:** old, stable, effectively unmaintained.

### mholtzscher/spacy_readability — https://github.com/mholtzscher/spacy_readability
spaCy pipeline component adding readability metadata to Doc objects: Flesch-Kincaid grade and reading ease, Dale-Chall, SMOG (per README). English only; small project. An updated fork for spaCy v3 exists at https://github.com/kswanjitsu/readability.

### HLasse/TextDescriptives — https://github.com/HLasse/TextDescriptives
Modern spaCy-based library, the best-maintained general "text dimensions" tool found.
- **What it computes (multiple dimensions):** descriptive statistics (token counts, sentence length mean/SD), readability formulas (Flesch etc. via `readability` module), POS proportions, **dependency statistics (mean dependency distance — a syntax/working-memory proxy)**, **information-theoretic measures (entropy, per-word entropy)**, and **quality metrics** (non-alpha ratio, duplicates). Docs: https://hlasse.github.io/TextDescriptives/
- **Languages:** whatever spaCy model is loaded (English best supported; any spaCy language).
- **Evidence:** built on readability research (dependency distance literature cited in docs), no built-in difficulty validation.
- **Maintenance:** active, version 2.8.4 with hosted documentation.

### koRpus (R) — https://github.com/unDocUMeantIt/koRpus
R package for readability analysis with classic formulas (Flesch, LIX, etc.) plus language modules (en, de, fr, es, it, nl, ru, ...). Maintained on CRAN (https://cran.r-project.org/web/packages/koRpus/). No Arabic.

## 2. Research-grade feature extractors (multi-dimension)

### TRUNAJOD2.0 — https://github.com/dpalmasan/TRUNAJOD2.0
Python text-complexity library built on spaCy (JOSS paper: https://www.theoj.org/joss-papers/joss.03153/10.21105.joss.03153.pdf). The richest open-source implementation of **discourse/cohesion and psycholinguistic dimensions**:
- **What it computes:** sentence coherence (semantic similarity between adjacent sentences), synonym overlap, **pronoun density and pronoun:noun ratio (givenness/anaphora)**, emotion lexicon measures, lexico-semantic norms, **TTR-based and tunable TTR lexical-diversity metrics**, **discourse-marker-based connectivity measures**, parse-tree similarity as a syntactic-complexity proxy, clause-count heuristics and periphrasis detection, and **entity-grid / entity-graph coherence models** (Barzilay & Lapata-style discourse coherence).
- **Languages:** "most indices could be computed for different languages, currently we mostly support Spanish" (README). English works via spaCy pipelines; no Arabic.
- **Evidence:** used in readability research (paper above); no Arabic validation.
- **Maintenance:** moderate; research code with recent activity.

### LFTK — https://github.com/brucewlee/lftk
"Linguistic Feature ToolKit" (BEA @ ACL 2023; paper: https://arxiv.org/html/2305.15878). Successor of LingFeat (EMNLP 2021, https://github.com/brucewlee/lingfeat).
- **What it computes:** a large catalogue of handcrafted features (the paper claims the largest of its kind) across families including word/syllable counts, **Kuperman et al. word-age-of-acquisition proxies (`a_kup_pw`)**, POS counts, subordinating/coordination conjunctions, sentence and clause measures — covering **vocabulary, syntax, and discourse dimensions** in one API over spaCy.
- **Evidence:** the paper reports it "was tested on readability assessment, essay scoring..." with downstream ML use.
- **Languages:** English (spaCy pipelines).
- **Maintenance:** v1.0.9; research-grade, slow-moving.

### Coh-Metrix-Port — https://github.com/nilc-nlp/coh-metrix-port
Python adaptation of Coh-Metrix (the reference tool for cohesion indices) to Brazilian Portuguese. **Dimension: discourse/cohesion and referential cohesion** (pronoun incidence, connectives, latent semantic analysis coherence). Portuguese/English only, no Arabic. Research maintenance. Useful as an open blueprint for reimplementing Coh-Metrix dimensions (the original Coh-Metrix is closed).

Also in this class: **vwoloszyn/pylinguistics** (https://github.com/vwoloszyn/pylinguistics) — readability metrics for Portuguese and English.

## 3. Vocabulary dimension: lexical diversity & word frequency

### LexicalRichness — https://github.com/lsys/lexicalrichness
Small Python module for **textual lexical richness (vocabulary dimension)**.
- **What it computes:** type-token ratio (TTR), root TTR, corrected TTR, **MSTTR (mean segmental TTR)**, **MATTR (moving-average TTR)**, **MTLD (Measure of Textual Lexical Diversity)**, **HD-D**, Mass TTR and related indices (docs: https://lexicalrichness.readthedocs.io/). These correct TTR's dependence on text length — important for whole-book scoring.
- **Languages:** language-agnostic (works on any token list, including Arabic after segmentation).
- **Evidence:** README cites the vocabulary-knowledge and writing-quality literature (McCarthy & Jarvis 2007; Šišková 2012).
- **Maintenance:** stable, on conda-forge, modest activity.

### wordfreq — https://github.com/rspeer/wordfreq
Word-frequency database across **32 languages, including Arabic**.
- **What it computes:** `word_frequency(word, lang)` and `top_n_list()`, with `zipf_frequency()` — the standard input for **word-rarity / vocabulary-difficulty features** and for vocabulary-coverage measures (the 95%/98% known-words rule can be computed directly with this data).
- **Evidence:** frequency is one of the strongest known predictors of word difficulty; the repo itself publishes no prediction experiments.
- **Maintenance caveat:** the README states frequencies are a **snapshot through about 2021** and "the data is unlikely to be updated again" (SUNSET.md, https://github.com/rspeer/wordfreq/blob/master/SUNSET.md). Last release v3.2, Jan 2025. Still the best-maintained multilingual frequency DB, but frozen.

## 4. Arabic-specific readability tools

### OsmanReadability — https://github.com/drelhaj/OsmanReadability
Open-source tool for the **Osman Arabic readability metric** (El-Haj & Rayson, "OSMAN – A Novel Arabic Readability Metric", LREC 2016).
- **What it computes:** an Arabic adaptation of Flesch/Fog that adds a "**Faseeh**" linguistic factor for Arabic fluency/complexity; scores texts **with or without tashkeel** (diacritics), estimating syllables when tashkeel is absent — directly relevant to the **diacritics dimension**.
- **Form:** Java (originally Stanford-tokenizer/Farasa based; since Aug 2020 uses regex tokenization, fully open source). Also integrated into textstat as `textstat.osman()`.
- **Evidence:** normed on Arabic texts (see the LREC 2016 paper; corpus included in repo as `Osman_UN_Corpus`).
- **Maintenance:** last README update Jul 2025, 25 stars; archived-feeling but functional, and living on inside textstat.

### CAMeL Tools — https://github.com/CAMeL-Lab/camel_tools
NYU Abu Dhabi CAMeL Lab's suite of Arabic NLP tools — the standard open-source toolkit for the **morphology dimension** that underlies Arabic difficulty.
- **What it computes/does:** morphological **disambiguation and diacritization (d3)**, **tokenization (d3tok / MADAMIRA-style segmentation of clitics)**, lemmatization, POS tagging, spell checking, dialect/MSA identification (**MSA-vs-dialect dimension**), sentiment. These produce the morphological features (clitic count, lemma vs surface form, diacritization rate) that a scorer needs.
- **Languages:** Arabic only.
- **Evidence:** used as the morphological backbone of the BAREC 2025 winning systems (MorphoArabia explicitly credits the d3tok analyzer — see below).
- **Maintenance:** actively maintained; PyPI v1.5.7 (https://pypi.org/project/camel-tools/).

### CAMeL-Lab/samer-arabic-readability — https://github.com/CAMeL-Lab/samer-arabic-readability
Code, models, and data for "Strategies for Arabic Readability Modelling" (ArabicNLP 2024, ACL).
- **What it does:** trains readability models over the **SAMER corpus** (vocabulary-level readability annotations per word, plus text-level levels), using transformers + CAMeL Tools; includes data preparation, training and evaluation scripts (Python, PyTorch Lightning).
- **Dimension:** learned Arabic readability, including a **word-level readability** signal (per-word difficulty annotations) rather than formula-based surface features.
- **Maintenance:** research snapshot (last commits Jul 2024).

### BAREC ecosystem — Arabic readability on a 19-level scale
BAREC is a large Arabic readability benchmark (sentence- and document-level) with grades mapped to a **1–19 readability scale**; data is distributed via Hugging Face (https://huggingface.co/datasets/CAMeL-Lab/BAREC-Shared-Task-2025-sent and .../BAREC-Shared-Task-2025-doc).
- **Shared task 2025 eval code:** https://github.com/CAMeL-Lab/barec-shared-task-2025
- **MorphoArabia (BAREC 2025 system):** https://github.com/astral-fate/barec-Arabic-Readability-Assessment — fine-tuned regression model over **morphologically analyzed text (CAMeL Tools d3tok)** plus seven engineered lexical features; predicts the 1–19 score; reports **peak QWK 84.2** on the strict sentence-level test set (evidence that morphology-aware modeling outperforms surface tokenization for Arabic difficulty).
- **BAREC 2026 shared task (2nd edition, sentence-level, strict + open tracks):** https://github.com/zaher-m/BAREC-Shared-Task-2026_SLR-ST and https://github.com/zaher-m/BAREC-Shared-Task-2026_SLR-OT. A strong 2026 entry: https://github.com/thylinao1/barec-2026-readability — an ensemble of Arabic-encoder fine-tunes with tuned cutpoints, **QWK 85.4, 2nd on both sentence-level tracks**.
- **Why it matters:** this is the closest open-source analogue to "Lexile for Arabic": an ordinal scale trained from school-grade labels, scored per sentence, with public leaderboards showing what predicts difficulty.

### DARES — https://github.com/ArabicNLP-UK/DARES-Readability-Dataset
"Dataset for Arabic Readability Estimation of School Materials" (DETERMIT 2024 workshop @ LREC-COLING 2024): Arabic school textbooks/curriculum materials (Saudi Arabia) with readability supervision; experiments fine-tune **CamelBERT** and other transformers. Related experiments repo: https://github.com/DamithDR/arabic-readability-assessment. **Dimension:** whole-book/curriculum difficulty in MSA; evidence of transformer vs feature baselines is in the accompanying papers.

### Nouran-Khallaf/Arabic-Readability-Corpus — https://github.com/Nouran-Khallaf/Arabic-Readability-Corpus
Corpus for **Arabic sentence-difficulty classification**, compiled from sources with existing difficulty labels (per repo description). Useful as labeled data; maintenance unknown.

### abdoo606/text-stats — https://github.com/abdoo606/text-stats
Practical CLI/library computing readability plus keyword extraction and sentiment for **English and Arabic** (stopword-aware keywords; lexicon sentiment). Lightweight surface features; maintenance unclear.

### Arabic infrastructure relevant to difficulty dimensions
- **pyarabic** — https://github.com/linuxscout/pyarabic: character normalization, tashkeel stripping/handling, Arabic letter utilities — needed for any Arabic scorer's preprocessing.
- **Mishkal** — https://github.com/linuxscout/mishkal: Arabic **text vocalization (automatic tashkeel)** — enables measuring "diacritized vs undiacritized" difficulty and restoring vowel information for syllable estimation.
- **Farasa** — https://github.com/qcri/FarasaSegmenter (+ Python wrapper https://github.com/MagedSaeed/farasapy): high-accuracy **morphological segmentation of clitics**, a direct source of morphological-complexity features for Arabic (clitic count per word).

## 5. Reader-level → text-level matching (learned, multilingual)

### ReadMe++ — https://github.com/tareknaous/readme
- **What it is:** multilingual, multi-domain readability dataset: **9,757 sentences in Arabic, English, French, Hindi, Russian**, annotated for **CEFR levels (1–6)**; ships a Python package (`pip install readmepp`) with fine-tuned predictors per language (`ReadMe(lang='ar'|'en'|...).predict(sentence)` → CEFR level), models on Hugging Face (`tareknaous/readabert-ar`, `readabert-en`, etc.).
- **Evidence:** the benchmark paper (Naous et al., arXiv:2305.14463) evaluates multilingual models across domains (Wikipedia, news, textbooks, clinical, product reviews).
- **Why it matters:** the only ready-to-use open-source system found that maps a text to a **reader-facing level (CEFR)** for **both English and Arabic** — the closest existing "reader matching" tool for our project.
- **Maintenance:** research release (2023), package pinned to older transformers, but models remain downloadable.

### CEFR classifiers (English)
- https://github.com/rj-pal/CEFR-text-classification — fine-tuned transformer classifier assigning CEFR levels to ESL teaching material.
- https://github.com/AMontgomerie/CEFR-English-Level-Predictor — NLP system predicting a text's CEFR reading-difficulty level (built on the EFCAMDAT-style learner-text line of work).
- **Dimension:** reader-level matching (CEFR A1–C2) rather than text features; useful as the "map text score → level" layer.

### Cross-domain caution
A 2026 BEA paper found via this survey — "Transformer-based readability classifiers are worse than you think: Evidence from cross-domain Arabic readability assessment" (https://aclanthology.org/2026.bea-1.52.pdf) — shows Arabic readability models trained on one domain (e.g. news) degrade badly on others (e.g. books), which argues for combining learned scores with interpretable per-dimension features rather than trusting a single fine-tuned classifier.

## 6. Maintenance summary

| Repo | Languages | Dimensions covered | Maintenance |
|---|---|---|---|
| textstat | en (+ multi via Pyphen, ar via Osman) | surface formulas, vocabulary lists | Very active (2026) |
| py-readability-metrics | en | surface formulas | Dormant |
| andreasvc/readability | en/de/nl | surface formulas | Dormant |
| spacy_readability (+kswanjitsu fork) | en | surface formulas | Small/dormant |
| TextDescriptives | any spaCy lang | surface, POS, dependency distance, entropy, quality | Active |
| TRUNAJOD2.0 | es (en via spaCy) | cohesion, emotion, syntax, lexical diversity | Moderate |
| LFTK | en | broad handcrafted (vocab, syntax, AoA) | Research-grade |
| Coh-Metrix-Port | pt/en | cohesion/discourse | Research-grade |
| LexicalRichness | agnostic | lexical diversity | Stable |
| wordfreq | 32 incl. ar | word frequency/rarity | Frozen data (2021), releases continue |
| OsmanReadability | ar | Arabic formula incl. Faseeh, tashkeel handling | Dormant (in textstat) |
| CAMeL Tools | ar | morphology, diacritization, segmentation, dialect ID | Active |
| samer-arabic-readability | ar | learned readability, word-level labels | Research snapshot |
| BAREC repos & models | ar | learned 19-level readability | Active (2025–2026 shared tasks) |
| DARES | ar | school-material readability | Research snapshot |
| ReadMe++ | en, ar, fr, ru, hi | learned CEFR (1–6) | Research release |
| CEFR predictors | en | learned CEFR | Small projects |

## 7. Takeaway: dimensions already measurable from open source

1. **Vocabulary/rarity & familiarity** — wordfreq (both languages), Dale-Chall lists (en), LFTK age-of-acquisition (en), SAMER word-level annotations (ar).
2. **Syntax** — sentence length everywhere; clause/parse features in TRUNAJOD, LFTK, TextDescriptives (dependency distance); no Arabic-specific syntactic feature library exists (must be built on CAMeL Tools / Farasa output).
3. **Morphology (Arabic)** — CAMeL Tools segmentation/diacritization gives clitic counts and diacritization rates; MorphoArabia shows morphology-aware input measurably improves prediction (QWK 84.2 vs weaker surface baselines).
4. **Discourse/cohesion** — TRUNAJOD (entity grid, discourse markers, coherence) and Coh-Metrix-Port; English/Portuguese/Spanish only, not Arabic.
5. **Diacritics (tashkeel) handling** — Osman metric scores with/without tashkeel; Mishkal/CAMeL Tools can diacritize; no tool scores *diacritization load* as a difficulty dimension directly.
6. **Reader-level matching** — CEFR via ReadMe++ (en+ar) and CEFR predictors (en); 19-level BAREC scale (ar); no open-source Lexile-style reader/book matching exists for either language — this is the clearest gap.
7. **No open-source tool combines** per-dimension interpretable features with a reader-facing level scale for full books in both languages; the components to build one exist in the repos above.
