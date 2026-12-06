# Open-Source GitHub Survey: Text Difficulty Dimensions, Readability Systems, and Reader-Book Matching (English & Arabic)

This report surveys open-source GitHub repositories that score text difficulty, linguistic complexity, and readability in **English** and **Arabic**. Every claim comes from public GitHub repositories, their documentation, or papers linked directly from them.

Open-source readability code has moved well past word- and sentence-length formulas. Across active Python and Java repositories, text difficulty breaks down into **nine dimensions**: surface length, vocabulary rarity, lexical diversity, psycholinguistic/conceptual load, syntax, morphology, discourse/cohesion (including book-scale narrative load), information theory, and Arabic script/register features (diacritics and dialect).

---

## 1. Dimensions of Text Difficulty in GitHub Toolkits

### 1.1 Surface and Orthographic Length
- **What it measures and how it is computed:** Raw text-unit lengths: mean words per sentence, characters or syllables per word, and share of long words (>6 letters in LIX) or polysyllabic words ($\ge 3$ syllables in SMOG and Gunning Fog). For Arabic, [drelhaj/OsmanReadability](https://github.com/drelhaj/OsmanReadability/blob/master/src/org/project/osman/process/OsmanReadability.java) (El-Haj & Rayson, 2016) splits syllables into short (consonant + short vowel), long (consonant + long vowel or consonant + short vowel + sukun), and stressed syllables, weighting long and stressed syllables higher (e.g., $\times 2$).
- **Language support:** **Both** English and Arabic. English syllable counting uses hyphenation/vowel-group rules ([textstat/textstat](https://github.com/textstat/textstat)); Arabic relies on diacritics or regex heuristics ([drelhaj/OsmanReadability](https://github.com/drelhaj/OsmanReadability)).
- **Predictive evidence:** Useful as a fast baseline, but GitHub benchmarks show surface formulas trail multi-dimensional linguistic and hybrid models on graded corpora such as WeeBit and OneStopEnglish ([brucewlee/lingfeat](https://github.com/brucewlee/lingfeat), Lee et al., 2021).
- **Tools:** [textstat/textstat](https://github.com/textstat/textstat), [cdimascio/py-readability-metrics](https://github.com/cdimascio/py-readability-metrics), [andreasvc/readability](https://github.com/andreasvc/readability), [HLasse/TextDescriptives](https://github.com/HLasse/TextDescriptives), [chartbeat-labs/textacy](https://github.com/chartbeat-labs/textacy), [drelhaj/OsmanReadability](https://github.com/drelhaj/OsmanReadability).

### 1.2 Vocabulary Sophistication and Word Rarity
- **What it measures and how it is computed:** How rare or advanced a book's words are against general usage or graded word lists:
  - **Zipf frequency:** Base-10 logarithmic word frequency (`zipf_frequency(word, lang)`), roughly 1 (very rare) to 7 (function words), summarized by mean, median, or low-frequency tail share ([rspeer/wordfreq](https://github.com/rspeer/wordfreq), Speer).
  - **Graded word-list coverage:** Share of words outside a familiar list (3,000-word Dale-Chall list in [textstat/textstat](https://github.com/textstat/textstat)), or token share across CEFR tiers A1–C2 ([Maximax67/cefrpy](https://github.com/Maximax67/cefrpy)) and Arabic SAMER tiers 1–5 ([CAMeL-Lab/samer-arabic-readability](https://github.com/CAMeL-Lab/samer-arabic-readability)).
  - **Range and sense-aware level:** Document dispersion and academic-list overlap in TAALES ([LCR-ADS-Lab/TAALES-doc](https://github.com/LCR-ADS-Lab/TAALES-doc), Kyle et al.), and word-sense-aware CEFR grading ([fulan233/cefr-lexical-sophistication](https://github.com/fulan233/cefr-lexical-sophistication)).
- **Language support:** **Both** English and Arabic. `wordfreq` supports `en` and `ar` (Arabic is a tier 5/7 "Large" list built from Wikipedia, Subtitles, News, Web, and Twitter, with NFKC normalization and diacritic/tatweel stripping). English has CEFR lexicons (`Words-CEFR-Dataset`, `olp-en-cefrj`); Arabic has the 40,000-lemma, 5-level SAMER readability lexicon ([CAMeL-Lab/samer-add-on](https://github.com/CAMeL-Lab/samer-add-on)).
- **Predictive evidence:** Lexical-level features (`Lex` / `D3Lex`) paired with CAMeL Tools preprocessing are core inputs in CAMeL Lab's SAMER and BAREC pipelines ([CAMeL-Lab/barec-shared-task-2025](https://github.com/CAMeL-Lab/barec-shared-task-2025)), and `worddiff` is a primary family in LFTK ([brucewlee/lftk](https://github.com/brucewlee/lftk), Lee & Lee, 2023). Isolated per-dimension correlation numbers are not uniformly published in these READMEs.
- **Tools and lexicons:** [rspeer/wordfreq](https://github.com/rspeer/wordfreq), [Maximax67/cefrpy](https://github.com/Maximax67/cefrpy), [Maximax67/Words-CEFR-Dataset](https://github.com/Maximax67/Words-CEFR-Dataset), [openlanguageprofiles/olp-en-cefrj](https://github.com/openlanguageprofiles/olp-en-cefrj), [CAMeL-Lab/samer-arabic-readability](https://github.com/CAMeL-Lab/samer-arabic-readability), [LCR-ADS-Lab/TAALES-doc](https://github.com/LCR-ADS-Lab/TAALES-doc), [brucewlee/lftk](https://github.com/brucewlee/lftk).

### 1.3 Lexical Diversity and Richness
- **What it measures and how it is computed:** How broadly a book's vocabulary varies instead of repeating words. Raw Type-Token Ratio ($\text{TTR} = \text{types}/\text{tokens}$) drops as book length grows, so open-source libraries compute length-stable indices ([LCR-ADS-Lab/TAALED](https://github.com/LCR-ADS-Lab/TAALED); [LSYS/LexicalRichness](https://github.com/LSYS/LexicalRichness)):
  - **MATTR (Moving-Average TTR):** Mean TTR across a sliding window of fixed token length (e.g., 50 words).
  - **MTLD (Measure of Textual Lexical Diversity):** Mean length of sequential spans keeping TTR above a threshold (typically 0.72).
  - **HD-D / vocd-D:** Hypergeometric probability of seeing each type in a fixed random draw (e.g., 42 tokens).
  - **Frequency-spectrum measures:** Yule's $K$ and $I$, Simpson's $D$, and Herdan's $V_m$.
- **Language support:** **Both** English and Arabic. `LexicalRichness` and `lexical_diversity` accept any tokenized text, but Arabic books must be lemmatized first (via [CAMeL-Lab/camel_tools](https://github.com/CAMeL-Lab/camel_tools)) so attached clitics and inflections do not inflate unique-word counts.
- **Predictive evidence:** `TAALED` and `LFTK` treat MATTR, MTLD, and HD-D as standard readability and proficiency features while warning against plain TTR on variable-length texts ([LCR-ADS-Lab/TAALED](https://github.com/LCR-ADS-Lab/TAALED); [brucewlee/lftk](https://github.com/brucewlee/lftk)). Standalone whole-book correlation figures are not reported in these repos.
- **Tools:** [LSYS/LexicalRichness](https://github.com/LSYS/LexicalRichness), [kristopherkyle/lexical_diversity](https://github.com/kristopherkyle/lexical_diversity), [LCR-ADS-Lab/TAALED](https://github.com/LCR-ADS-Lab/TAALED), [PredictiveHire/ph-lexical-diversity](https://github.com/PredictiveHire/ph-lexical-diversity), [brucewlee/lftk](https://github.com/brucewlee/lftk).

### 1.4 Psycholinguistic and Conceptual / Background-Knowledge Load
- **What it measures and how it is computed:** How abstract, late-learned, or knowledge-heavy a text's concepts are:
  - **Age of Acquisition (AoA):** Mean/max typical age a word is learned, using Kuperman et al. (2012) norms (>30,000 English words) or MRC norms ([brucewlee/lingfeat](https://github.com/brucewlee/lingfeat)).
  - **Concreteness, imageability, familiarity:** 1–5 ratings mapped from the MRC Psycholinguistic Database and Lancaster Sensorimotor Norms ([jrrobison1/wordtangible](https://github.com/jrrobison1/wordtangible)) or Brysbaert/MRC tables ([LCR-ADS-Lab/TAALES-doc](https://github.com/LCR-ADS-Lab/TAALES-doc)).
  - **Corpus-knowledge features:** LingFeat's Advanced Semantic (`AdSem`) branch derives Wikipedia (`WoKF_`), WeeBit (`WBKF_`), and OneStopEnglish (`OSKF_`) knowledge features to proxy conceptual familiarity ([brucewlee/lingfeat](https://github.com/brucewlee/lingfeat)).
  - **LLM-inferred norms:** Estimating AoA, iconicity, valence, and arousal when human norms are missing ([hagi-hara/psychfeaturesllm](https://github.com/hagi-hara/psychfeaturesllm)).
- **Language support:** **English only** out of the box in surveyed GitHub readability repos. No open-source Arabic psycholinguistic norm tables appeared in this GitHub search; LLM-based estimation (`PsychFeaturesLLM`) is an untested option for Arabic.
- **Predictive evidence:** Hybrid models pairing LingFeat's 255 features—including `AdSem` knowledge features and Kuperman AoA—with transformers report roughly **99% accuracy on OneStopEnglish** and **90.5% on WeeBit** ([brucewlee/lingfeat](https://github.com/brucewlee/lingfeat), Lee et al., 2021).
- **Tools:** [brucewlee/lingfeat](https://github.com/brucewlee/lingfeat), [brucewlee/lftk](https://github.com/brucewlee/lftk), [jrrobison1/wordtangible](https://github.com/jrrobison1/wordtangible), [LCR-ADS-Lab/TAALES-doc](https://github.com/LCR-ADS-Lab/TAALES-doc), [hagi-hara/psychfeaturesllm](https://github.com/hagi-hara/psychfeaturesllm).

### 1.5 Syntactic Complexity
- **What it measures and how it is computed:** Sentence structure and parsing load:
  - **Dependency distance:** Mean and standard deviation of linear token distance $|i - \text{head}(i)|$ between dependent and head, plus share of adjacent dependencies ($|i - \text{head}(i)| = 1$) ([HLasse/TextDescriptives](https://github.com/HLasse/TextDescriptives), Hansen et al.).
  - **Clausal subordination and phrasal elaboration:** Clauses per sentence/T-unit, dependent-clause ratios, noun-phrase elaboration, and verb-argument construction sophistication ([kristopherkyle/TAASSC](https://github.com/kristopherkyle/TAASSC)).
  - **Tree structure and POS ratios:** Phrase counts, Universal POS ratios (`partofspeech` in [brucewlee/lftk](https://github.com/brucewlee/lftk)), and adjacent parse-tree similarity ([dpalmasan/TRUNAJOD2.0](https://github.com/dpalmasan/TRUNAJOD2.0), Palma, 2021).
- **Language support:** **Both** English and Arabic via different parsers. English uses spaCy (`TextDescriptives`, `LFTK`, `TAASSC`). Because spaCy lacks a high-accuracy native Arabic dependency parser, Arabic syntax on GitHub uses **Universal Dependencies (UD)** or **CATiB** parsers: [stanfordnlp/stanza](https://github.com/stanfordnlp/stanza) (`ar` trained on PADT UD) and [CAMeL-Lab/camel_parser](https://github.com/CAMeL-Lab/camel_parser) (SuPar Biaffine over CATiB and UD, with dialect support in `camel_parser_dialects`). Dependency distance and subordination counts transfer directly across UD outputs for both languages.
- **Predictive evidence:** Higher dependency distance and subordination mark harder processing in `TextDescriptives` and `TAASSC` ([HLasse/TextDescriptives](https://github.com/HLasse/TextDescriptives); [kristopherkyle/TAASSC](https://github.com/kristopherkyle/TAASSC)); `Synta` is one of LingFeat's five core branches ([brucewlee/lingfeat](https://github.com/brucewlee/lingfeat)).
- **Tools:** [HLasse/TextDescriptives](https://github.com/HLasse/TextDescriptives), [brucewlee/lftk](https://github.com/brucewlee/lftk), [kristopherkyle/TAASSC](https://github.com/kristopherkyle/TAASSC), [dpalmasan/TRUNAJOD2.0](https://github.com/dpalmasan/TRUNAJOD2.0), [CAMeL-Lab/camel_parser](https://github.com/CAMeL-Lab/camel_parser), [stanfordnlp/stanza](https://github.com/stanfordnlp/stanza).

### 1.6 Morphological Complexity (Critical for Arabic)
- **What it measures and how it is computed:** How much grammar is packed inside single whitespace-separated words via proclitics (conjunctions, prepositions, `Al-`), roots/derivational patterns, inflections, and enclitic pronouns:
  - **Clitic segmentation (`D3Tok`):** Splitting words into proclitics + stem + enclitics via contextual disambiguation ([CAMeL-Lab/camel_tools](https://github.com/CAMeL-Lab/camel_tools); [CAMeL-Lab/barec-shared-task-2025](https://github.com/CAMeL-Lab/barec-shared-task-2025)). Features include clitics per word, stem-to-word ratio, and candidate-analysis count per unvowelled word (ambiguity).
  - **Morphological databases:** Disambiguating surface tokens to lemmas and morphological bundles using `calima-msa-r13` (MSA) and `calima-egy-r13` (Egyptian) with MLE or BERT disambiguators ([CAMeL-Lab/camel_tools](https://github.com/CAMeL-Lab/camel_tools)).
  - **Classical fluency markers (`Faseeh`):** Counting formal/complex Arabic morphological indicators per word in `OsmanReadability.java` ([drelhaj/OsmanReadability](https://github.com/drelhaj/OsmanReadability/blob/master/src/org/project/osman/process/OsmanReadability.java)).
- **Language support:** **Primarily Arabic** (English inflection is minor and typically absorbed by syllable/lemma metrics).
- **Predictive evidence:** CAMeL Lab's SAMER and BAREC codebases pair `D3Tok` morphological decomposition with `D3Lex` lexical features as primary readability inputs ([CAMeL-Lab/samer-arabic-readability](https://github.com/CAMeL-Lab/samer-arabic-readability); [CAMeL-Lab/barec-shared-task-2025](https://github.com/CAMeL-Lab/barec-shared-task-2025)), and OSMAN embeds `faseehPerWords` directly in its formula ([drelhaj/OsmanReadability](https://github.com/drelhaj/OsmanReadability)).
- **Tools:** [CAMeL-Lab/camel_tools](https://github.com/CAMeL-Lab/camel_tools), [CAMeL-Lab/samer-arabic-readability](https://github.com/CAMeL-Lab/samer-arabic-readability), [CAMeL-Lab/barec-shared-task-2025](https://github.com/CAMeL-Lab/barec-shared-task-2025), [drelhaj/OsmanReadability](https://github.com/drelhaj/OsmanReadability), [stanfordnlp/stanza](https://github.com/stanfordnlp/stanza) (MWT expansion).

### 1.7 Discourse, Cohesion, and Whole-Book Narrative Structure
- **What it measures and how it is computed:** How clearly ideas, entities, and events link across sentences, paragraphs, and chapters:
  - **Lexical overlap and connectives:** Adjacent sentence/paragraph lemma and content-word overlap, synonym overlap, LSA semantic overlap, and connective density (>150 indices in [LCR-ADS-Lab/TAACO](https://github.com/LCR-ADS-Lab/TAACO), Crossley, Kyle & McNamara).
  - **Embedding coherence:** First-order cosine similarity (sentence $i$ to $i+1$) and second-order similarity ($i$ to $i+2$) ([HLasse/TextDescriptives](https://github.com/HLasse/TextDescriptives)).
  - **Entity Grids, Entity Graphs, and givenness:** Tracking entity grammatical roles across sentences, plus pronoun density and pronoun-to-noun ratios ([dpalmasan/TRUNAJOD2.0](https://github.com/dpalmasan/TRUNAJOD2.0); [brucewlee/lftk](https://github.com/brucewlee/lftk)).
  - **Book-scale narrative load:** Character count, coreference chains, dialogue/quotation share, and character social networks across novels ([booknlp/booknlp](https://github.com/booknlp/booknlp)).
- **Language support:** **English** has mature tools (`TAACO`, `TextDescriptives`, `LFTK`, `BookNLP`); `TRUNAJOD2.0` targets **Spanish** (spaCy-extensible). No dedicated **Arabic** GitHub cohesion-readability library surfaced, though lemma overlap and embedding coherence can be built on `CAMeL Tools` plus multilingual sentence embeddings.
- **Predictive evidence:** Discourse (`Disco`) is one of LingFeat/LFTK's core feature groups ([brucewlee/lingfeat](https://github.com/brucewlee/lingfeat)), and TAACO cohesion indices are built to predict comprehension beyond surface length ([LCR-ADS-Lab/TAACO](https://github.com/LCR-ADS-Lab/TAACO)). BookNLP is a literary NLP pipeline whose readability predictive power is untested in its repo.
- **Tools:** [LCR-ADS-Lab/TAACO](https://github.com/LCR-ADS-Lab/TAACO), [HLasse/TextDescriptives](https://github.com/HLasse/TextDescriptives), [dpalmasan/TRUNAJOD2.0](https://github.com/dpalmasan/TRUNAJOD2.0), [brucewlee/lftk](https://github.com/brucewlee/lftk), [booknlp/booknlp](https://github.com/booknlp/booknlp).

### 1.8 Information Theory and Predictability
- **What it measures and how it is computed:** Unpredictability and information density via **Shannon entropy** ($-\sum p(w)\log_2 p(w)$ over token distributions) and **perplexity** (surprise of token sequences under a frequency or language model) ([HLasse/TextDescriptives](https://github.com/HLasse/TextDescriptives)).
- **Language support:** **Both** English and Arabic (language-agnostic on tokenized text or language models).
- **Predictive evidence:** Shipped in `TextDescriptives` (`textdescriptives/information_theory`) as a general complexity component; standalone readability correlations are not published in the repo.
- **Tools:** [HLasse/TextDescriptives](https://github.com/HLasse/TextDescriptives).

### 1.9 Arabic-Specific Dimensions: Diacritics (Tashkeel) and MSA vs. Dialect
- **What it measures and how it is computed:**
  - **Diacritization (Tashkeel) density:** Share of Arabic letters carrying short vowels (`fatha`, `damma`, `kasra`, `sukun`, `shadda`, `tanwin`). Beginner books carry dense tashkeel; adult books omit most marks, raising reading ambiguity. [linuxscout/pyarabic](https://github.com/linuxscout/pyarabic) detects, counts, and strips tashkeel; [CAMeL-Lab/camel_tools](https://github.com/CAMeL-Lab/camel_tools) (`camel_diac`) and [linuxscout/mishkal](https://github.com/linuxscout/mishkal) restore diacritics automatically for syllable counting and disambiguation.
  - **MSA vs. regional dialect (diglossia):** Arabic novels often mix Modern Standard Arabic narration with Egyptian, Levantine, or Gulf dialogue. `camel_tools.dialectid` classifies **MSA and 25 city dialects** (aggregable to country/region), enabling exact MSA-vs-dialect ratios per chapter or book ([CAMeL-Lab/camel_tools](https://github.com/CAMeL-Lab/camel_tools)).
- **Language support:** **Arabic only.**
- **Predictive evidence:** OSMAN notes that tashkeel governs exact Arabic syllable counts and requires restoration (e.g., via Mishkal) on unvowelled text ([drelhaj/OsmanReadability](https://github.com/drelhaj/OsmanReadability)). No GitHub readability benchmark in this survey isolated dialect share as a standalone readability predictor.
- **Tools:** [CAMeL-Lab/camel_tools](https://github.com/CAMeL-Lab/camel_tools), [linuxscout/pyarabic](https://github.com/linuxscout/pyarabic), [linuxscout/mishkal](https://github.com/linuxscout/mishkal), [drelhaj/OsmanReadability](https://github.com/drelhaj/OsmanReadability).

---

## 2. Existing Readability Formulas and Systems on GitHub

### 2.1 English Readability Formulas
Implemented in [textstat/textstat](https://github.com/textstat/textstat), [cdimascio/py-readability-metrics](https://github.com/cdimascio/py-readability-metrics), [HLasse/TextDescriptives](https://github.com/HLasse/TextDescriptives), and [chartbeat-labs/textacy](https://github.com/chartbeat-labs/textacy):

| Formula | Core Equation | Output Scale |
| :--- | :--- | :--- |
| **Flesch Reading Ease** | $206.835 - 1.015(\text{words}/\text{sents}) - 84.6(\text{syllables}/\text{words})$ | 0–100 (higher = easier) |
| **Flesch-Kincaid Grade** | $0.39(\text{words}/\text{sents}) + 11.8(\text{syllables}/\text{words}) - 15.59$ | US school grade |
| **Gunning Fog** | $0.4 \times [(\text{words}/\text{sents}) + 100(\text{complex words}/\text{words})]$ | Years of schooling |
| **SMOG** | $1.0430\sqrt{\text{polysyllables} \times (30/\text{sents})} + 3.1291$ | US school grade |
| **Coleman-Liau** | $0.0588 L - 0.296 S - 15.8$ ($L$: letters/100w; $S$: sents/100w) | US school grade |
| **ARI** | $4.71(\text{chars}/\text{words}) + 0.5(\text{words}/\text{sents}) - 21.43$ | US school grade |
| **Dale-Chall** | $0.1579 \times \%\,\text{difficult} + 0.0496(\text{words}/\text{sents})$ (+3.6365 if $>5\%$) | Grade band (familiar list) |
| **LIX** | $(\text{words}/\text{sents}) + (100 \times \text{words}_{>6\text{ letters}}/\text{words})$ | ~20 (easy) to >60 (hard) |

### 2.2 Arabic Readability Formulas and Graded Systems
- **OSMAN:** Hosted in Java at [drelhaj/OsmanReadability](https://github.com/drelhaj/OsmanReadability/blob/master/src/org/project/osman/process/OsmanReadability.java) (El-Haj & Rayson, 2016) and ported to Python in [textstat/textstat](https://github.com/textstat/textstat) (`textstat.osman(text)`):
  $$\text{OSMAN} = 200.791 - 1.015 \times \text{wordsPerSentence} - 24.18143403 \times (\text{percentComplexWords} + \text{syllablesPerWords} + \text{faseehPerWords} + \text{percentLongWords})$$
  The Java repo also computes Arabic adaptations of **ARI**, **LIX**, **Fog**, and **Flesch**.
- **Classical Arabic Indices (AARI, Dawood, Al-Heeti):** Al-Tamimi et al.'s (2014) AARI, Dawood (word/sentence length, frequency, nominal clauses, definite nouns), and Al-Heeti (average word length) lack a canonical standalone GitHub Python package and are usually scripted on top of `CAMeL Tools` or `NLTK`.
- **SAMER (5 Levels):** [CAMeL-Lab/samer-arabic-readability](https://github.com/CAMeL-Lab/samer-arabic-readability) and [CAMeL-Lab/samer-add-on](https://github.com/CAMeL-Lab/samer-add-on) score Arabic readability across 5 tiers using a 40,000-lemma lexicon and `CAMeL Tools`.
- **BAREC (19 Levels):** [CAMeL-Lab/barec-shared-task-2025](https://github.com/CAMeL-Lab/barec-shared-task-2025) provides a 19-level ordinal scale (1–19) for sentence- and document-level Arabic readability, evaluated primarily by **Quadratic Weighted Kappa (QWK)** plus exact accuracy, $\pm 1$ adjacent accuracy, and average distance.
- **Neural Arabic Classifiers:** [DamithDR/arabic-readability-assessment](https://github.com/DamithDR/arabic-readability-assessment) fine-tunes CAMeLBERT on Arabic readability corpora (DARES).

---

## 3. Matching Reader Level to Book Level (GitHub Approaches)

1. **95%–98% Known-Word Coverage on CEFR Word Lists:** Tools tokenize and lemmatize a book, strip proper nouns via spaCy NER, and check what cumulative CEFR tier covers **98%** (comfortable independent reading) or **95%** (instructional/stretch reading) of running tokens. GitHub repos: [Maximax67/cefrpy](https://github.com/Maximax67/cefrpy), [Maximax67/Words-CEFR-Dataset](https://github.com/Maximax67/Words-CEFR-Dataset), [openlanguageprofiles/olp-en-cefrj](https://github.com/openlanguageprofiles/olp-en-cefrj), [michigan-musicer/cefr-text-vocab-scanner](https://github.com/michigan-musicer/cefr-text-vocab-scanner), [jjacobhalbe/vocabulary-level-grader-file](https://github.com/jjacobhalbe/vocabulary-level-grader-file).
2. **CEFR Document Classifiers (English & Arabic):** Supervised models assign A1–C2 bands directly to texts ([AMontgomerie/CEFR-English-Level-Predictor](https://github.com/AMontgomerie/CEFR-English-Level-Predictor); [RJ-pal/CEFR-text-classification](https://github.com/RJ-pal/CEFR-text-classification)). For bilingual alignment, [UniversalCEFR](https://github.com/UniversalCEFR) ([UniversalCEFR/universalcefr-data-directory](https://github.com/UniversalCEFR/universalcefr-data-directory), EMNLP 2025, arXiv:2506.01419) unifies 505,000+ CEFR-labeled segments across 13 languages, including **both English and Arabic**.
3. **Lexile-Style Dual-Scale Regression:** Open-source approximations like [eannefawcett/lexile-determination-v2](https://github.com/eannefawcett/lexile-determination-v2) regress sentence length and word frequency onto Lexile labels for full books (e.g., Project Gutenberg) to place texts on a single continuous scale.
4. **Arabic Leveled-Lexicon and 19-Level Matching:** [CAMeL-Lab/samer-add-on](https://github.com/CAMeL-Lab/samer-add-on) flags words above a reader's chosen tier (1–5) using the 40K-lemma SAMER lexicon—an Arabic parallel to 95%/98% coverage. Pairing SAMER coverage with BAREC's 19-level scale ([CAMeL-Lab/barec-shared-task-2025](https://github.com/CAMeL-Lab/barec-shared-task-2025)) enables fine "comfort vs. slight stretch" ($L$ vs. $L+1/L+2$) recommendations.

**Whole-Book Takeaways from GitHub Code:** Whole-book scoring needs (a) length-stable diversity (`MTLD`/`MATTR` over `TTR`), (b) chapter/window aggregation to catch difficulty spikes, (c) NER filtering so character/place names do not count as unknown vocabulary (`cefrpy`), and (d) Arabic lemmatization (`CAMeL Tools`) before frequency or diversity scoring.

---

## 4. Master GitHub Repository Catalog

| Repository | Features / Dimensions | Language Support | Maintenance Status |
| :--- | :--- | :--- | :--- |
| [textstat/textstat](https://github.com/textstat/textstat) | Surface counts, Flesch, FK, SMOG, Fog, ARI, Coleman-Liau, Dale-Chall, LIX, OSMAN | English, multilingual, Arabic (`osman`) | **Active** (`0.7.x` & ongoing releases) |
| [cdimascio/py-readability-metrics](https://github.com/cdimascio/py-readability-metrics) | Flesch, FK, Fog, ARI, Coleman-Liau, Dale-Chall, SMOG, Linsear Write, Spache | English (NLTK) | **Archival/stable** (`v1.4.4`; minimal 2023–2025 commits) |
| [andreasvc/readability](https://github.com/andreasvc/readability) | Surface readability formulas | English / surface multilingual | **Low / stable** |
| [HLasse/TextDescriptives](https://github.com/HLasse/TextDescriptives) | Surface, readability (LIX/RIX), dependency distance, 1st/2nd-order coherence, entropy, perplexity | English & multilingual (spaCy v3+) | **Active** (`v2.0+`, active docs/issues) |
| [brucewlee/lftk](https://github.com/brucewlee/lftk) | 220+ handcrafted features: `wordsent`, `worddiff`, `partofspeech`, `entity`, `lexicalvariation`, syntax, discourse | English + multilingual (spaCy) | **Active** (BEA @ ACL 2023; replaces LingFeat) |
| [brucewlee/lingfeat](https://github.com/brucewlee/lingfeat) | 255 English features: AdSem (Wikipedia/WeeBit/OSE), Disco, Synta, LxSem (Kuperman AoA), ShTra | English | **Superseded** by `lftk` (EMNLP 2021) |
| [dpalmasan/TRUNAJOD2.0](https://github.com/dpalmasan/TRUNAJOD2.0) | Readability, parse-tree similarity, clauses, Entity Grid/Graph coherence, givenness, discourse markers | Spanish primary (spaCy-extensible) | **Light maintenance** (JOSS 2021; occasional fixes) |
| [LSYS/LexicalRichness](https://github.com/LSYS/LexicalRichness) | TTR, MATTR, MTLD, HDD, vocd, Yule's K/I, Herdan's Vm, Simpson's D | Language-agnostic | **Maintained** (`v0.5.0`/`0.5.1` 2023; 2024–2025 commits) |
| [kristopherkyle/lexical_diversity](https://github.com/kristopherkyle/lexical_diversity) & [LCR-ADS-Lab/TAALED](https://github.com/LCR-ADS-Lab/TAALED) | Length-stable diversity: MATTR, MTLD, HDD, TTR variants | Language-agnostic / English | **Maintained** (academic lab suite) |
| [kristopherkyle/TAASSC](https://github.com/kristopherkyle/TAASSC) | Clausal subordination, phrasal elaboration, usage-based constructions | English | **Maintained** (academic lab) |
| [LCR-ADS-Lab/TAACO](https://github.com/LCR-ADS-Lab/TAACO) | 150+ local/global cohesion indices: overlap, LSA similarity, connectives | English | **Maintained** (academic lab) |
| [LCR-ADS-Lab/TAALES-doc](https://github.com/LCR-ADS-Lab/TAALES-doc) | Lexical sophistication: frequency, range, academic lists, concreteness, familiarity | English (`TAALES_ES` Spanish) | **Maintained** (academic lab) |
| [rspeer/wordfreq](https://github.com/rspeer/wordfreq) | Multi-corpus word frequency & `zipf_frequency`; Arabic normalization | 40+ langs incl. `en` & `ar` | **Data frozen (~2021)** (`SUNSET.md`); light packaging upkeep |
| [jrrobison1/wordtangible](https://github.com/jrrobison1/wordtangible) | Concreteness/abstractness (MRC & Lancaster Sensorimotor Norms) | English | **Research / utility** |
| [hagi-hara/psychfeaturesllm](https://github.com/hagi-hara/psychfeaturesllm) | Psycholinguistic norms (AoA, iconicity, valence, arousal) via norms & LLMs | English | **Research repo** |
| [chartbeat-labs/textacy](https://github.com/chartbeat-labs/textacy) | Readability metrics, lexical diversity, preprocessing on spaCy | English & multilingual (spaCy) | **Maintained** |
| [booknlp/booknlp](https://github.com/booknlp/booknlp) | Book-scale character clustering, coreference, quotes, character networks, events | English, French | **Maintained** (research pipeline) |
| [CAMeL-Lab/camel_tools](https://github.com/CAMeL-Lab/camel_tools) | Morphology (`calima-msa/egy`), disambiguation, diacritization, 25-dialect + MSA ID, NER | Arabic (MSA + dialects) | **Active** (`v1.5.0` Mar 2023 – `v1.5.7` Sep 2025) |
| [CAMeL-Lab/camel_parser](https://github.com/CAMeL-Lab/camel_parser) | Arabic syntactic dependency parsing (CATiB & UD) | Arabic (MSA + dialect variant) | **Active** (CAMeL Lab) |
| [CAMeL-Lab/samer-arabic-readability](https://github.com/CAMeL-Lab/samer-arabic-readability) & [CAMeL-Lab/samer-add-on](https://github.com/CAMeL-Lab/samer-add-on) | 5-level Arabic readability, 40K-lemma lexicon, `D3Tok`/`D3Lex`, Docs highlighter | Arabic | **Active / research** (CAMeL Lab) |
| [CAMeL-Lab/barec-shared-task-2025](https://github.com/CAMeL-Lab/barec-shared-task-2025) | 19-level Arabic readability benchmark (sentence & doc), QWK / ±1 Acc | Arabic | **Active** (ArabicNLP / EMNLP 2025) |
| [drelhaj/OsmanReadability](https://github.com/drelhaj/OsmanReadability) | OSMAN, Faseeh, short/long/stressed Arabic syllables, tashkeel, Arabic ARI/LIX/Fog | Arabic | **Stable / updated** (`Osman2020.jar`, regex refactor) |
| [DamithDR/arabic-readability-assessment](https://github.com/DamithDR/arabic-readability-assessment) | CAMeLBERT Arabic readability classifier (DARES) | Arabic | **Research repo** |
| [stanfordnlp/stanza](https://github.com/stanfordnlp/stanza) | Neural tokenization, MWT expansion, lemmatization, POS, UD `depparse` | 70+ langs incl. `en` & `ar` (PADT) | **Active** (Stanford NLP) |
| [linuxscout/pyarabic](https://github.com/linuxscout/pyarabic) & [linuxscout/mishkal](https://github.com/linuxscout/mishkal) | Tashkeel detection/stripping (`pyarabic`) & automatic vocalization (`mishkal`) | Arabic | **Maintained** |
| [Maximax67/cefrpy](https://github.com/Maximax67/cefrpy) & [Maximax67/Words-CEFR-Dataset](https://github.com/Maximax67/Words-CEFR-Dataset) | Word/text CEFR scoring with spaCy NER filtering (CEFR-J + Google N-grams) | English | **Maintained** |
| [openlanguageprofiles/olp-en-cefrj](https://github.com/openlanguageprofiles/olp-en-cefrj) | CEFR-J vocabulary and grammar profiles | English | **Stable dataset** |
| [UniversalCEFR/universalcefr-data-directory](https://github.com/UniversalCEFR/universalcefr-data-directory) | 505K+ CEFR-labeled texts across 13 languages | 13 langs incl. **English & Arabic** | **Active** (EMNLP 2025; arXiv:2506.01419) |
| [eannefawcett/lexile-determination-v2](https://github.com/eannefawcett/lexile-determination-v2) | Lexile-style regression on books (Project Gutenberg) | English | **Research / prototype** |
