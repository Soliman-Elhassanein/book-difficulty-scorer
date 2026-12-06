# Academic Research on Reading Difficulty Dimensions for English and Arabic Books

Readability research has moved far past two-variable word- and sentence-length formulas. Surveys in computational linguistics and reading science split text difficulty into independent linguistic, cognitive, and script-specific dimensions ([Collins-Thompson, 2014](https://doi.org/10.1075/itl.165.2.01col); [Vajjala, 2022](https://aclanthology.org/2022.lrec-1.574/); [Nassiri, Cavalli-Sforza & Lakhouaja, 2023](https://doi.org/10.1145/3571510)). Scoring these pillars separately matters for whole books: two books with the same overall grade score can be hard for completely different reasons—rare vocabulary in one, nested syntax in another, or unvoweled Modern Standard Arabic (MSA) mixed with dialectal dialogue in a third.

Below are nine independent difficulty dimensions across English and Arabic, existing readability systems (classical, feature-based, and neural/LLM), and reader-to-text matching frameworks.

---

## 1. Independent Dimensions of Text Difficulty

| Dimension | English | Arabic | Core Signal |
| :--- | :---: | :---: | :--- |
| 1. Lexical Complexity & Vocabulary | Yes | Yes | Word rarity, length-stable diversity, leveled word lists |
| 2. Psycholinguistic Word Load | Yes | Sparse norms | Age of acquisition, concreteness, word prevalence |
| 3. Morphological Complexity | Moderate | Critical | Clitics, roots/patterns, morphological ambiguity |
| 4. Syntactic Complexity | Yes | Yes | Clause depth, dependency distance, phrase density |
| 5. Discourse, Cohesion & Narrativity | Yes | Partial tools | Referential/semantic overlap, connectives, entity chains |
| 6. Conceptual & Information-Theoretic | Yes | Yes | Idea density, LM surprisal/perplexity, domain jargon |
| 7. Diacritization (*Tashkeel*) & Script | No | Critical | Vocalization density, homograph ambiguity, visual crowding |
| 8. Diglossia & Variety Distance | Minor | Critical | MSA vs. Dialectal Arabic (DA) vs. Classical Arabic (CA) |
| 9. Whole-Book Structural & Variance | Yes | Yes | Chapter/slice spikes, book length, global entity load |

### 1.1 Lexical Complexity and Vocabulary Load

**Measures and computation:** Tracks how rare, varied, and dense a book's words are:
- **Word rarity:** Mean and upper-tail (e.g., 90th-percentile) log frequency or Zipf score of content-word lemmas against a reference corpus, plus off-list word share.
- **Leveled word-list coverage:** Share of tokens outside graded bands (e.g., Dale-Chall 3,000 familiar words in English; five-level SAMER lemmas in Arabic).
- **Length-stable diversity:** Raw Type-Token Ratio ($\text{TTR} = V/N$) drops with length and fails across whole books. Research uses **MTLD** (mean length of sequential strings staying above 0.72 TTR) and **HD-D** (hypergeometric probability of seeing each type in a 42-token draw) ([McCarthy & Jarvis, 2010](https://doi.org/10.3758/BRM.42.2.381)).
- **Density and word length:** Content-word ratio; mean characters/syllables per word and share of long words ($\ge 3$ syllables in English; $>5$ letters or $>4$ syllables in Arabic OSMAN).

**Languages:** Both. Arabic frequency must be computed on **lemmas** (and optionally roots), not raw surface tokens, because clitics and inflections fragment one word into dozens of forms ([Al Khalil, Habash & Jiang, 2020](https://aclanthology.org/2020.lrec-1.373/)).

**Evidence:** Word rarity is the strongest single predictor in English and Arabic readability models ([Collins-Thompson, 2014](https://doi.org/10.1075/itl.165.2.01col); [Crossley, Skalicky & Dascalu, 2019](https://doi.org/10.1111/1467-9817.12283); [Saddiki et al., 2018](https://aclanthology.org/W18-3703/)). Because news-corpus frequency mislabels everyday children's words as rare, human-leveled lexicons like SAMER add clear value ([Al Khalil et al., 2020](https://aclanthology.org/2020.lrec-1.373/)).

**Tools/resources:** *English:* **SUBTLEX-US** ([Brysbaert & New, 2009](https://doi.org/10.3758/BRM.41.4.977)), **TAALES 2.0** ([Kyle, Crossley & Berger, 2018](https://doi.org/10.3758/s13428-017-0924-4)), **LFTK** ([Lee & Lee, 2023](https://aclanthology.org/2023.bea-1.1/)). *Arabic:* **SAMER Readability Lexicon** (26,578 5-level MSA lemmas; [Al Khalil et al., 2020](https://aclanthology.org/2020.lrec-1.373/)), **Aralex** ([Boudelaa & Marslen-Wilson, 2010](https://doi.org/10.3758/BRM.42.2.481)), **BAREC** ([Elmadani, Habash & Taha-Thomure, 2025](https://aclanthology.org/2025.findings-acl.842/)).

### 1.2 Psycholinguistic and Cognitive Word Load

**Measures and computation:** Captures retrieval and mental-imagery effort beyond frequency, aggregated over content words (mean, SD, upper quantiles):
- **Age of Acquisition (AoA):** Estimated age when a word is learned ([Kuperman, Stadthagen-Gonzalez & Brysbaert, 2012](https://doi.org/10.3758/s13428-012-0210-4)).
- **Concreteness:** 1–5 rating of physical tangibility (*dog, stone* vs. *paradigm, sovereignty*) ([Brysbaert, Warriner & Kuperman, 2014](https://doi.org/10.3758/s13428-013-0403-5)).
- **Word Prevalence:** Share of native speakers who know the word exists ([Brysbaert, Mandera, McCormick & Keuleers, 2019](https://doi.org/10.3758/s13428-018-1077-9)).
- **Polysemy / semantic depth:** Mean WordNet sense count and hypernym depth.

**Languages:** Strong in English; **sparse in Arabic**, where large crowdsourced AoA/concreteness/prevalence norms lag behind English, leaving Arabic tools to rely on SAMER or embeddings.

**Evidence:** Word Concreteness is a primary factor in Coh-Metrix ([Graesser, McNamara & Kulikowich, 2011](https://doi.org/10.3102/0013189X11413260)) and ETS TextEvaluator ([Sheehan et al., 2014](https://doi.org/10.1086/678294)). AoA and prevalence explain unique variance in comprehension and ease ratings above corpus frequency ([Crossley et al., 2019](https://doi.org/10.1111/1467-9817.12283); [Brysbaert et al., 2019](https://doi.org/10.3758/s13428-018-1077-9)).

**Tools/resources:** Kuperman AoA (30k), Brysbaert Concreteness (40k) and Prevalence (62k), **TAALES 2.0** ([Kyle et al., 2018](https://doi.org/10.3758/s13428-017-0924-4)), **Coh-Metrix** ([Graesser et al., 2011](https://doi.org/10.3102/0013189X11413260)), **LFTK** ([Lee & Lee, 2023](https://aclanthology.org/2023.bea-1.1/)).

### 1.3 Morphological Complexity

**Measures and computation:** Measures grammatical and derivational density inside words:
- **Clitic/affix density:** Mean proclitics (Arabic *wa-*, *bi-*, *al-*) and enclitics per token, plus derivational/inflectional affixes.
- **Inflectional/derivational spread:** Type-to-lemma and lemma-to-root ratios.
- **Morphological ambiguity:** Mean valid analyses per unvoweled token from an analyzer.
- **Root and pattern (*wazn*) load (Arabic):** Share of rare verbal forms, broken plurals, and passive participles, plus surface vs. root/pattern frequency gaps ([Boudelaa & Marslen-Wilson, 2010](https://doi.org/10.3758/BRM.42.2.481); [Saiegh-Haddad, 2018](https://doi.org/10.1177/0022219417720460)).

**Languages:** Moderate in English; **critical in Arabic**, where non-concatenative roots/patterns combine with agglutinative clitics so one whitespace token can equal a whole clause.

**Evidence:** [Saddiki et al. (2018)](https://aclanthology.org/W18-3703/) combined MADAMIRA morphological features with lexical and syntactic cues, reaching **94.8% accuracy** on L1 Arabic (75% error reduction) and **72.4%** on L2 Arabic (45% error reduction). Morphology is also an explicit tier criterion in BAREC ([Habash et al., 2025](https://aclanthology.org/2025.law-1.30/)).

**Tools/resources:** **CAMeL Tools** ([Obeid et al., 2020](https://aclanthology.org/2020.lrec-1.868/)), **Aralex** ([Boudelaa & Marslen-Wilson, 2010](https://doi.org/10.3758/BRM.42.2.481)), spaCy/Stanza for English.

### 1.4 Syntactic Complexity

**Measures and computation:** Tracks working-memory load during sentence parsing:
- **Sentence length and spread:** Mean words per sentence (ASL), variance, and upper quantiles.
- **Clause and T-unit metrics:** Mean length of clause (MLC), clauses per T-unit (C/T), dependent clauses per clause (DC/C), and complex nominals per clause (CN/C) from **L2SCA** ([Lu, 2010](https://doi.org/10.1075/ijcl.15.4.02lu)).
- **Parse tree depth:** Mean and max constituency or dependency tree height ([Vajjala & Meurers, 2012](https://aclanthology.org/W12-2019/)).
- **Mean Dependency Distance (MDD):** Average linear distance between heads and dependents: $\text{MDD} = \frac{1}{n-1}\sum_{i=1}^{n-1}|DD_i|$ ([Liu, 2008](https://doi.org/10.17791/jcs.2008.9.2.159)).
- **Structural & Arabic cues:** Left-embeddedness (words before main verb), passive ratio, NP modifiers; in Arabic, *idafa* chain depth, nominal vs. verbal sentence ratios, and *wa-* run-on coordination where sparse punctuation inflates naive sentence length ([Nassiri et al., 2023](https://doi.org/10.1145/3571510)).

**Languages:** Both (Arabic parsers are weaker on classical/dialectal prose).

**Evidence:** Core pillar in Coh-Metrix ([Graesser et al., 2011](https://doi.org/10.3102/0013189X11413260)) and TextEvaluator ([Sheehan et al., 2014](https://doi.org/10.1086/678294)); SLA syntactic cues boosted accuracy in [Vajjala & Meurers (2012)](https://aclanthology.org/W12-2019/). However, [Feng et al. (2010)](https://aclanthology.org/C10-2032/) found simple sentence length rivals costlier constituency features once LM and discourse cues are present.

**Tools/resources:** **L2SCA** ([Lu, 2010](https://doi.org/10.1075/ijcl.15.4.02lu)), **LFTK** ([Lee & Lee, 2023](https://aclanthology.org/2023.bea-1.1/)), spaCy/Stanza UD parsers (EN/AR), **BAREC-TB** ([Elmadani et al., 2025](https://aclanthology.org/2025.findings-acl.842/)).

### 1.5 Discourse, Cohesion, and Narrativity

**Measures and computation:** Captures cross-sentence linking and genre structure:
- **Referential cohesion:** Adjacent- and all-sentence overlap of nouns, content lemmas, stems, and pronouns ([Graesser et al., 2011](https://doi.org/10.3102/0013189X11413260); [Crossley, Kyle & Dascalu, 2019](https://doi.org/10.3758/s13428-018-1142-4)).
- **Semantic cohesion:** Cosine similarity of adjacent sentences/paragraphs using LSA, Word2Vec, or dense embeddings ([Crossley et al., 2019](https://doi.org/10.3758/s13428-018-1142-4)).
- **Deep cohesion:** Density of causal, logical, and temporal connectives (*because, therefore, meanwhile*) ([Graesser et al., 2011](https://doi.org/10.3102/0013189X11413260)).
- **Entity density & coherence:** Entities per sentence ([Feng et al., 2010](https://aclanthology.org/C10-2032/)) and **Entity Grid** grammatical-role transitions ([Barzilay & Lapata, 2008](https://aclanthology.org/J08-1001/)).
- **Discourse relations & narrativity:** Rhetorical relations ([Pitler & Nenkova, 2008](https://aclanthology.org/D08-1020/)) and story vs. expository cues (pronouns/past verbs vs. nouns/passives; [Graesser et al., 2011](https://doi.org/10.3102/0013189X11413260)).

**Languages:** Both for overlap, connectives, and embeddings; coreference and discourse parsers are much sparser in Arabic.

**Evidence:** [Pitler & Nenkova (2008)](https://aclanthology.org/D08-1020/) found discourse relations among the strongest predictors of human readability ratings, and [Feng et al. (2010)](https://aclanthology.org/C10-2032/) showed strong gains from entity density. Notably, Coh-Metrix shows a **genre interaction**: narrative fiction stays easy with *lower* explicit overlap, whereas informational books require high cohesion ([Graesser et al., 2011](https://doi.org/10.3102/0013189X11413260)).

**Tools/resources:** **Coh-Metrix** ([Graesser et al., 2011](https://doi.org/10.3102/0013189X11413260)), **TAACO 2.0** ([Crossley, Kyle & Dascalu, 2019](https://doi.org/10.3758/s13428-018-1142-4)), multilingual sentence-transformers / CAMeLBERT.

### 1.6 Conceptual, Propositional, and Information-Theoretic Load

**Measures and computation:** Captures idea density and background-knowledge demand when surface words look simple:
- **Propositional / Idea Density (P-density):** Ratio of propositions to words, approximated from POS tags (verbs, adjectives, adverbs, prepositions, conjunctions, adjusted for auxiliaries) via **CPIDR** ([Brown et al., 2008](https://doi.org/10.3758/BRM.40.2.540)).
- **Language-Model Surprisal / Perplexity:** Mean token negative log-probability under an $n$-gram or neural LM ([Collins-Thompson & Callan, 2005](https://doi.org/10.1002/asi.20243); [Martinc, Pollak & Robnik-Šikonja, 2021](https://aclanthology.org/2021.cl-1.6/)). Metaphors, idioms, and dense arguments raise surprisal.
- **Domain load & implicit meaning:** Topic specialization (LDA), technical term density, and figurative/inferential load (*Level of Meaning* in TextEvaluator, [Sheehan et al., 2014](https://doi.org/10.1086/678294); cognitive tiers in BAREC, [Habash et al., 2025](https://aclanthology.org/2025.law-1.30/)).

**Languages:** Both (neural LM perplexity applies directly to both).

**Evidence:** In-domain LM features had the highest individual predictive power in [Feng et al. (2010)](https://aclanthology.org/C10-2032/), and unsupervised neural perplexity transfers across languages ([Martinc et al., 2021](https://aclanthology.org/2021.cl-1.6/)). True world-knowledge demand remains the hardest pillar without reader modeling or LLMs ([Vajjala, 2022](https://aclanthology.org/2022.lrec-1.574/)).

**Tools/resources:** **CPIDR** ([Brown et al., 2008](https://doi.org/10.3758/BRM.40.2.540)), KenLM / Hugging Face causal LMs, **TextEvaluator** ([Sheehan et al., 2014](https://doi.org/10.1086/678294)).

### 1.7 Arabic Diacritization (*Tashkeel*) and Script Load

**Measures and computation:** Adult Arabic books usually omit short vowels (*fatha, kasra, damma*) and marks (*shadda, sukun, tanwin*). Concrete features:
- **Diacritic density:** Share of consonants carrying marks (unvoweled vs. partial vs. full).
- **Homograph ambiguity rate:** Share of unvoweled tokens with multiple valid vocalized lemmas/POS tags (e.g., *كتب* = *kataba* "wrote", *kutiba* "was written", or *kutub* "books").
- **Formal script markers (*Faseeh*):** Formal *hamza* forms (*ء، ئ، ؤ*) and endings tracked in OSMAN ([El-Haj & Rayson, 2016](https://aclanthology.org/L16-1038/)).
- **Punctuation sparsity:** Average tokens between sentence-ending marks.

**Languages:** Arabic only.

**Evidence:** Studies reveal a **reader-skill reversal**:
- For **children and L2 learners**, diacritics substantially aid decoding and comprehension by resolving homographs ([Abu-Rabia, 2001](https://doi.org/10.1023/A:1008147606320); [Saiegh-Haddad & Schiff, 2016](https://doi.org/10.1080/10888438.2016.1174309)).
- For **skilled adult L1 readers**, eye-tracking shows **selective** diacritics help disambiguate homographic verbs (e.g., passives), while **full** diacritization causes visual crowding and slightly slows reading ([Hermena et al., 2015](https://doi.org/10.1037/xhp0000032); [Hermena et al., 2021](https://doi.org/10.1371/journal.pone.0259987)).

**Tools/resources:** **CAMeL Tools** ([Obeid et al., 2020](https://aclanthology.org/2020.lrec-1.868/)); **Mishkal** ([El-Haj & Rayson, 2016](https://aclanthology.org/L16-1038/)).

### 1.8 Arabic Diglossia and Variety Distance (MSA vs. Dialectal vs. Classical)

**Measures and computation:** Native speakers grow up with Spoken/Dialectal Arabic (DA), while books use MSA, Classical Arabic (CA), or mixed prose (MSA narration + regional dialogue):
- **Variety mix & code-switching:** Sentence/paragraph probabilities for MSA, CA, and regional DA, plus narration-to-dialogue switch rates.
- **Diglossic lexical distance:** Share of words unique to MSA/CA rather than shared with spoken dialects ([Saiegh-Haddad & Schiff, 2016](https://doi.org/10.1080/10888438.2016.1174309)).

**Languages:** Critical in Arabic (minor register analogue in English for archaic/dialect fiction).

**Evidence:** Spoken-to-MSA distance lowers decoding accuracy and fluency from childhood through adolescence ([Saiegh-Haddad & Schiff, 2016](https://doi.org/10.1080/10888438.2016.1174309); [Saiegh-Haddad, 2018](https://doi.org/10.1177/0022219417720460)), and language variant strongly affects Arabic NLP models ([Inoue et al., 2021](https://aclanthology.org/2021.wanlp-1.10/)). Dialectal dialogue raises difficulty for MSA-trained L2 learners, while CA archaisms raise difficulty for both L1 and L2 readers.

**Tools/resources:** **CAMeL Tools Dialect Identifier** / **MADAR** ([Salameh, Bouamor & Habash, 2018](https://aclanthology.org/C18-1113/); [Obeid et al., 2020](https://aclanthology.org/2020.lrec-1.868/)); **CAMeLBERT** (`MSA`, `DA`, `CA`, `Mix`; [Inoue et al., 2021](https://aclanthology.org/2021.wanlp-1.10/)).

### 1.9 Whole-Book Structural and Long-Document Load

**Measures and computation:** Academic datasets usually score short excerpts, not whole books. Book-level systems add:
- **Length / stamina:** Total book word count (used in ATOS).
- **Slice/chapter variance:** Scoring fixed slices (e.g., Lexile's **125-word slices**) or chapters and reporting median plus upper-tail spikes (e.g., P50 vs. P90).
- **Form & global entity load:** Dialogue-to-narration ratio, paragraph length, structural layout ([Sheehan et al., 2014](https://doi.org/10.1086/678294)), and cumulative distinct characters/entities across chapters.

**Languages:** Both.

**Evidence:** Lexile and ATOS replaced 3×100-word manual samples with full-book scanning because sampling misrates uneven books. Open academic corpora (CLEAR, DARES, BAREC) still annotate mostly sentences or short excerpts ([Crossley et al., 2023](https://doi.org/10.3758/s13428-022-01802-x); [Elmadani et al., 2025](https://aclanthology.org/2025.findings-acl.842/)).

---

## 2. Existing Readability Formulas and Systems

### 2.1 English Systems

- **Classical formulas:** **Flesch Reading Ease** ([Flesch, 1948](https://doi.org/10.1037/h0057532): $206.835 - 1.015(\text{W/S}) - 84.6(\text{Syl/W})$), **Flesch-Kincaid Grade** ([Kincaid et al., 1975](https://eric.ed.gov/?id=ED108134): $0.39(\text{W/S}) + 11.8(\text{Syl/W}) - 15.59$), **Coleman-Liau** ([Coleman & Liau, 1975](https://doi.org/10.1037/h0076540): $0.0588L - 0.296S - 15.8$), **Dale-Chall** (1948; sentence length + words outside a 3,000-word list), and **SMOG** (McLaughlin, 1969; polysyllabic words across 30 sentences). Fast, but blind to cohesion, concreteness, and conceptual load ([Collins-Thompson, 2014](https://doi.org/10.1075/itl.165.2.01col); [Crossley et al., 2019](https://doi.org/10.1111/1467-9817.12283)).
- **Multidimensional & full-book systems:** **Coh-Metrix** outputs 5 principal easability components ([Graesser et al., 2011](https://doi.org/10.3102/0013189X11413260)). **ETS TextEvaluator** outputs 8 independent dimensions plus grade level ([Sheehan et al., 2014](https://doi.org/10.1086/678294)). **Lexile** scores 125-word slices on log word frequency and sentence length via Rasch calibration. **ATOS** (Renaissance Learning) scans full books using sentence length, word length, graded vocabulary difficulty, and total word count. Open resources include **CAREC** ([Crossley et al., 2019](https://doi.org/10.1111/1467-9817.12283)), **CLEAR** (~4,700+ teacher-rated passages; [Crossley et al., 2023](https://doi.org/10.3758/s13428-022-01802-x)), and **LFTK** (220+ Python features; [Lee & Lee, 2023](https://aclanthology.org/2023.bea-1.1/)).

### 2.2 Arabic Systems and Corpora

- **Al-Heeti (1984):** Single-feature formula on average word length: $\text{Heeti} = 4.414(\text{AWL}) - 13.468$; misses Arabic morphology and syntax ([Nassiri et al., 2023](https://doi.org/10.1145/3571510)).
- **Al-Khalifa & Al-Ajlan (2010):** First corpus-based Arabic readability study (Saudi textbooks) combining shallow features, $n$-gram LMs, and SVMs (*Arabian Journal for Science and Engineering*, 35(2C), 103–124; reviewed in [Nassiri et al., 2023](https://doi.org/10.1145/3571510)).
- **AARI** ([Al-Tamimi et al., 2014](https://www.researchgate.net/publication/289487170_AARI_Automatic_Arabic_readability_index)): $\text{AARI}_{\text{Base}} = 3.28(\text{NOC}) + 1.43(\text{ACW}) + 1.24(\text{AWS})$, mapped via $\text{Grade} = (\text{AARI}_{\text{Base}} + 472.42)/1046.3$. Raw character count ($\text{NOC}$) makes AARI unusable as-is on full books.
- **OSMAN** ([El-Haj & Rayson, 2016](https://aclanthology.org/L16-1038/)): Adapts Flesch/Fog using Mishkal diacritization and a formal *Faseeh* word count ($H$):
  $$\text{OSMAN} = 200.791 - 1.015\left(\frac{A}{B}\right) - 24.181\left(\frac{C}{A} + \frac{D}{A} + \frac{G}{A} + \frac{H}{A}\right)$$
  ($A$=words, $B$=sentences, $C$=words $>5$ letters, $D$=syllables, $G$=words $>4$ syllables), validated on 73,000 parallel UN sentences.
- **Modern Arabic corpora & pipelines:** **Saddiki et al. (2018)** ([W18-3703](https://aclanthology.org/W18-3703/)) optimized features separately for L1 and L2 Arabic. **SAMER** (CAMeL Lab) built a leveled MSA corpus ([Al Khalil et al., 2018](https://aclanthology.org/L18-1366/)), a 26,578-lemma 5-level lexicon ([Al Khalil et al., 2020](https://aclanthology.org/2020.lrec-1.373/)), and a 15-novel simplification corpus ([Alhafni et al., 2024](https://arxiv.org/abs/2404.18615)). **DARES** ([El-Haj et al., 2024](https://aclanthology.org/2024.determit-1.10/)) offers 13,335 Saudi textbook items (`CAMeLBERT-mix`: ~0.91 coarse F1, ~0.68 fine F1). **BAREC** ([Habash et al., 2025](https://aclanthology.org/2025.law-1.30/); [Elmadani et al., 2025](https://aclanthology.org/2025.findings-acl.842/)) provides **69,441 manually annotated sentences (>1M words)** across **19 levels** and multiple domains, benchmarked in the **BAREC Shared Task 2025** ([Elmadani et al., 2025](https://aclanthology.org/2025.arabicnlp-sharedtasks.34/)).

### 2.3 Neural, Hybrid, and LLM Approaches (2020–2025)

Fine-tuned transformers (RoBERTa, DeBERTa, CAMeLBERT) beat purely feature-based models in-domain ([Martinc et al., 2021](https://aclanthology.org/2021.cl-1.6/)). While [Deutsch, Jasbi & Shieber (2020)](https://doi.org/10.18653/v1/2020.bea-1.1) saw little gain from adding handcrafted features on large corpora, [Lee, Jang & Lee (2021)](https://aclanthology.org/2021.emnlp-main.834/) achieved state-of-the-art gains by fusing RoBERTa with 255 linguistic features on smaller datasets. Newer systems score 14+ Wikipedia languages ([Trokhymovych et al., 2024](https://arxiv.org/abs/2406.01835)) or apply zero-shot GPT-4 scoring, which beats classical formulas on human correlation ([Trott & Rivière, 2024](https://arxiv.org/abs/2410.14028)). For whole books, neural/LLM models work best for holistic difficulty and conceptual load, while explicit pillars remain necessary for interpretability and chapter-level diagnostics.

---

## 3. Matching a Reader Level to a Text Level

### 3.1 Same-Scale Psychometric Matching (Rasch / Lexile)

The **Lexile Framework** adapts the dichotomous **Rasch IRT** model to place reader ability ($\beta_n$) and text difficulty ($\delta_i$) on one linear scale:
$$P(X=1 \mid \beta_n, \delta_i) = \frac{e^{\beta_n - \delta_i}}{1 + e^{\beta_n - \delta_i}}$$
Calibrated so $\beta_n = \delta_i$ predicts **75% comprehension**, books at or below $\beta_n$ sit in the **comfort zone** ($\ge 75\%$ comprehension), while books slightly above $\beta_n$ (Lexile's targeted window runs roughly -100L to +50L around $\beta_n$) offer a productive **stretch** above frustration (~50% comprehension). This supports estimating a reader's level from a short calibration quiz or books they already found comfortable.

### 3.2 Lexical Coverage Thresholds (95% vs. 98% Known Words)

Vocabulary-coverage research matches a reader's known words to a book's running tokens:
- **95% coverage (stretch floor):** ~1 unknown word in 20 gives minimal comprehension (~55–60% on tests) ([Hu & Nation, 2000](https://hdl.handle.net/10125/66973); [Laufer & Ravenhorst-Kalovski, 2010](https://nflrc.hawaii.edu/rfl/Item/104/)).
- **98% coverage (comfort target):** ~1 unknown word in 50 supports unassisted reading and reliable contextual guessing ([Hu & Nation, 2000](https://hdl.handle.net/10125/66973); [Nation, 2006](https://doi.org/10.3138/cmlr.63.1.59)).
- **Linear curve, not a cliff:** Across 661 learners in 8 countries, [Schmitt, Jiang & Grabe (2011)](https://doi.org/10.1111/j.1540-4781.2011.01146.x) found comprehension rises roughly linearly with known-word share rather than jumping abruptly at 95%, supporting 98% as the safest comfort target.

**English vs. Arabic coverage counts differ sharply:**
- **English:** ~4,000–5,000 word families (+ proper nouns) reach **95%**, and ~8,000–9,000 reach **98%** on novels and news ([Nation, 2006](https://doi.org/10.3138/cmlr.63.1.59); [Laufer & Ravenhorst-Kalovski, 2010](https://nflrc.hawaii.edu/rfl/Item/104/)).
- **Arabic:** Due to dense derivational morphology, [Masrai & Milton (2016/2017)](https://doi.org/10.1080/09571736.2016.1258720) estimated ~**9,000 lemmas for 95% coverage** and ~**14,000 lemmas for 98% coverage** on MSA corpora (educated native speakers averaged ~25,000 words). A bilingual tool must calibrate English and Arabic curves separately.

### 3.3 Proficiency Bands and L1 vs. L2 Profiles

Learner systems align books to **CEFR (A1–C2)** in English ([Xia, Kochmar & Briscoe, 2016](https://aclanthology.org/W16-0502/)) or **BAREC-19 / Arabi21** in Arabic ([Elmadani et al., 2025](https://aclanthology.org/2025.findings-acl.842/)). Both [Xia et al. (2016)](https://aclanthology.org/W16-0502/) and [Saddiki et al. (2018)](https://aclanthology.org/W18-3703/) show **native-child grade scales do not map cleanly to adult L2 readers**: adult learners handle abstract concepts well, yet struggle much more with unvoweled Arabic homographs, dialectal dialogue, and rare idioms.

### 3.4 Design Synthesis for a Bilingual Book Scorer

1. **Score pillars independently** (lexical/psycholinguistic, morphology, syntax, cohesion/narrativity, conceptual/LM surprisal, whole-book variance, plus Arabic *tashkeel* ambiguity and MSA/DA/CA mix).
2. **Match readers with two anchors:** personalized **lexical coverage** (~98% comfort vs. 95–97% stretch, using separate English word-family and Arabic lemma curves) paired with a **same-scale IRT or band score** (CLEAR/CEFR in English; BAREC-19 + SAMER in Arabic) adjusted for L1 vs. L2 status.
3. **Show chapter/slice profiles alongside the book average**, so readers can distinguish steady difficulty from isolated hard chapters.
