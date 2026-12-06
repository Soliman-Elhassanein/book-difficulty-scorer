# Book Reading Difficulty Research: General Web Sources (English and Arabic)

*Scope: Official reading-level framework docs, publisher and school leveling guides, Arabic leveled-reader platforms and curriculum bodies, commercial readability analyzers, and language-learning sites. Academic papers, Reddit, and GitHub are excluded.*

---

## 1. Independent Dimensions of Text Difficulty

Commercial analyzers, publisher guides, and curriculum standards break text difficulty into nine separate dimensions across English and Arabic.

### 1.1 Vocabulary and Semantic Load

* **What it measures and how it is computed:** Word rarity, abstractness, academic register, and lexical variety.
  * **Corpus word frequency:** Mean log frequency against a reference corpus, used by MetaMetrics' Lexile Text Analyzer [1][4] and Alef Education/MetaMetrics' Miqyas Al Dhad [31].
  * **Familiarity word-list coverage:** Share of running words *outside* a graded list—3,000 familiar 4th-grade words in New Dale-Chall [18], primary word lists in Spache [17], or the top 1,000 and 3,000 Arabic word forms in ReadNative [45].
  * **Headword band ceiling:** Count of base word families needed to read a book, used by the Extensive Reading Foundation (ERF) [21], Oxford Bookworms [23], and Cambridge English Readers [24].
  * **CEFR and academic profiling:** Word share by CEFR band (`A1`–`C2`) via the English Vocabulary Profile (EVP) and Coxhead's 570-family Academic Word List (AWL), computed in Text Inspector [16].
  * **Lexical diversity:** Text-length-independent word variety via `voc-d` and MTLD in Text Inspector [16].
  * **Word concreteness and academic demand:** Automated scores separating tangible words from abstract and textbook terms in ETS TextEvaluator [14] and Coh-Metrix / T.E.R.A. [15].
  * **Surface proxies:** Mean characters per word (ATOS, ARI, Coleman-Liau) or syllables per word (Flesch-Kincaid, Gunning Fog, SMOG) [17][18].
* **Languages:** Both English and Arabic. Raw word-length proxies break down in Arabic unless morphology is stripped first; frequency lists and leveled lexicons work for both.
* **Evidence of predictive power:** Word frequency is one of the two strongest quantitative predictors in English, forming half of the Lexile validity model [4] and a core variable in ATOS [8]. Timothy Shanahan notes that vocabulary and sentence length reliably sort books into broad grade bands, though they miss conceptual depth and cannot cleanly separate adjacent grades [28].
* **Tools, word lists, and corpora:** *English:* MetaMetrics multi-billion-word corpus [1], TASA word lists (ATOS) [7], Dale-Chall 3,000 list [18], EVP, AWL, BNC/COCA via Text Inspector [16], ETS TextEvaluator [14], Readable.com [17]. *Arabic:* Miqyas Al Dhad 70M-word corpus [31], SAMER 36,000-word readability-leveled thesaurus [38], Sketch Engine `arTenTen` (6.5B–7.5B tokens) [40], KSGAAL Falak Corpus [41], ReadNative [45].

### 1.2 Syntax and Sentence Complexity

* **What it measures and how it is computed:** Structural load a sentence places on working memory.
  * **Sentence length:** Mean words per sentence (`W/S`) in Lexile, ATOS, Flesch-Kincaid, Gunning Fog, ARI, and Dale-Chall, or sentences per 100 words in Coleman-Liau [17][18].
  * **Clause depth and grammar:** Embedded clauses, subordination, introductory phrases, and passive voice—automated in ETS TextEvaluator [14] and T.E.R.A. [15], flagged heuristically in Hemingway Editor [19], and rated qualitatively in Fountas & Pinnell [10] and Common Core / SCASS rubrics [12].
  * **Arabic clause typology:** Progression from verbless nominal sentences (*jumla ismiyya*) to compound sentences (*wa, fa, thumma*) to complex verbal sentences (*jumla fi'liyya*) with relative pronouns (*alladhi/allati*) and subordinate clauses, used by Nahla wa Nahil [34], Arabi21 [32], and Miqyas Al Dhad [31].
  * **Early-reader overlap and patterning:** Repeating sentence frames and word overlap across neighboring sentences, scored in MetaMetrics' Early Reading Indicators (650L and below) [3].
* **Languages:** Both English and Arabic. Looser punctuation in Arabic makes sentence segmentation a key preprocessing step before `W/S` is trustworthy.
* **Evidence of predictive power:** Core structural predictor in Lexile [2] and ATOS [7]. Shanahan warns that short sentences can mask hard prose (e.g., Hemingway scores easy on syntax while requiring heavy inference) [28].
* **Tools and libraries:** Lexile Text Analyzer [1], ETS TextEvaluator [14], T.E.R.A. [15], Hemingway Editor [19], QCRI Farasa (Arabic dependency parser/POS tagger) [39], CAMeL Tools [38].

### 1.3 Morphology and Word-Decoding Load

* **What it measures and how it is computed:** Effort needed to segment, decode, and map surface tokens to roots or lemmas.
  * **Arabic roots, patterns, and clitics:** Shift from simple stems and sound plurals to derived triliteral patterns (*awzan*), broken plurals (*jam' taksir*), and stacked proclitics/enclitics (attached conjunctions, prepositions, definite articles, pronouns), tracked by Miqyas Al Dhad [31] and Nahla wa Nahil [34].
  * **English decoding:** Syllable counts, polysyllabic word share (3+ syllables in Gunning Fog and SMOG) [18], affixes, irregular spellings, and phonics patterns—scored in MetaMetrics' Early Reading Indicators [3] and Fountas & Pinnell's "Words" pillar [10].
* **Languages:** Both, with much higher impact in Arabic. Because one Arabic graphic word can combine several grammatical units, unlemmatized token counts skew difficulty; LingQ explicitly notes that inflected languages need far higher raw surface-token counts than English for the same level [30].
* **Evidence of predictive power:** Miqyas Al Dhad calibrated morphological complexity across ~110,000 Arabic students and 8,000+ texts, though exact weights are proprietary [31]. MetaMetrics added English decoding metrics below 650L because frequency and sentence length under-predicted early difficulty [3].
* **Tools and libraries:** *Arabic:* CAMeL Tools (morphological analyzer, disambiguator, lemmatizer) [38], QCRI Farasa (segmenter, lemmatizer) [39]. *English:* Readable.com syllable counters [17], MetaMetrics Early Reading Indicators [3].

### 1.4 Diacritics (*Tashkeel* / *Harakat*) and Script Clarity

* **What it measures and how it is computed:** Presence and density of Arabic short-vowel marks (*fatha, damma, kasra, sukun, shadda, tanwin*). Computed directly as **diacritic density** (ratio of diacritic code points to base Arabic letters, or share of fully vs. partially vs. unvoweled words).
  * Arabi21 makes diacritics one of its 10 official leveling criteria [32]. Nahla wa Nahil [34] and Lingualism [44] apply full *tashkeel* at beginner tiers, selective *tashkeel* on ambiguous words at mid tiers, and unvoweled script at advanced tiers.
* **Languages:** Arabic only.
* **Evidence of predictive power:** General-web sources do not publish standalone correlation coefficients, but every major Arabic leveling framework [32][34][44] treats removing *tashkeel* as a major difficulty jump because readers must resolve homographs from grammar and context.
* **Tools and libraries:** Unicode diacritic counting (`U+064B`–`U+065F`, `U+0670`); automatic vocalization/restoration via CAMeL Tools [38] and Farasa [39].

### 1.5 Register, Diglossia, and Language Variety

* **What it measures and how it is computed:** Distance from everyday speech and formality of register (conversational, media, literary, academic, archaic).
  * **Arabic diglossia:** Arabi21 scores *vocabulary choice and proximity to spoken dialects* plus *text authenticity* (natural Arabic phrasing vs. stiff translation) [32]. Lingualism separates MSA readers from Egyptian, Levantine, Tunisian, and Moroccan dialect readers [44]. Al Jazeera Learning Arabic splits *General Language* from *Media Language* [43].
  * **English register:** Common Core / SCASS rubrics rate "Language Conventionality and Clarity" from conversational to archaic/domain-specific [12]. ETS TextEvaluator scores *Academic Language Demand* and *Interactive/Conversational Elements* [14].
* **Languages:** Both; diglossia makes this a primary axis for Arabic.
* **Evidence of predictive power:** Gulf curriculum bodies (KSGAAL [41], Qatar Foundation / Rasekh [42]) and Arabi21 [32] identify diglossia as a major literacy hurdle; no public numerical $R^2$ appears in general-web docs.
* **Tools and libraries:** *Arabic:* CAMeL Tools dialect identification (MSA vs. regional dialects) [38]. *English:* ETS TextEvaluator [14], Text Inspector (AWL and spoken/written corpus norms) [16].

### 1.6 Discourse, Cohesion, and Text Structure

* **What it measures and how it is computed:** How sentences link together and how the book is organized.
  * **Referential / lexical cohesion:** Overlap of content words, nouns, and coreferential pronouns across adjacent sentences and paragraphs (ETS TextEvaluator [14], Coh-Metrix / T.E.R.A. [15]).
  * **Deep / connective cohesion:** Density and variety of explicit causal, temporal, and logical connectives (*because, therefore, however*) [14][15].
  * **Narrativity and genre structure:** Familiar chronological storytelling vs. expository, persuasive, hybrid, or non-linear multi-subplot structures (T.E.R.A. [15], TextEvaluator [14], Fountas & Pinnell [10], SCASS [12], Arabi21 [32]).
* **Languages:** Both English and Arabic (included in Miqyas Al Dhad [31] and Arabi21 [32]).
* **Evidence of predictive power:** ETS TextEvaluator [14] and T.E.R.A. [15] show that cohesion and narrativity explain difficulty gaps missed by sentence-length formulas, especially between stories and informational texts.
* **Tools and libraries:** ETS TextEvaluator [14], Coh-Metrix / T.E.R.A. [15]; Arabic discourse scoring is mostly proprietary (e.g., Miqyas Al Dhad [31]).

### 1.7 Conceptual, Thematic, and Background-Knowledge Load

* **What it measures and how it is computed:** Meaning depth, cultural/disciplinary assumptions, and maturity above surface linguistics.
  * **Levels of meaning / purpose:** Single explicit theme vs. ambiguous, ironic, or competing themes (SCASS [12]).
  * **Abstractness and figurative language:** Concrete scenes vs. philosophical ideas, idioms, and metaphors (Arabi21 [32], Fountas & Pinnell [10], Reading A-Z [20]).
  * **Prior knowledge:** Everyday life vs. specialized STEM/historical knowledge or literary allusions (SCASS [12], CEFR [26], ACTFL [27]).
  * **Content maturity:** Separated from readability via Renaissance Interest Levels (`LY`/`MY`/`UY`) [8], Lexile Codes (`HL` High-Low, `AD` Adult-Directed, `NC` Non-Conforming) [6], and Arabi21 *Content Suitability* [32].
* **Languages:** Both English and Arabic.
* **Evidence of predictive power:** Common Core Appendix A [13], MetaMetrics [2], and Shanahan [28] agree that quantitative formulas fail most sharply when simple language carries implicit meaning or heavy prior-knowledge demands.
* **Tools and methods:** 4-band qualitative rubrics (Slightly to Exceedingly Complex in SCASS [12]); partial automated proxies via word concreteness [14][15] and academic/domain term density [16].

### 1.8 Book Length, Pacing, and Reading Stamina

* **What it measures and how it is computed:** Whole-book word count (`W`), words per page/line, and chaptering. Renaissance ATOS makes **total book word count** one of its four formula variables [8]. Arabi21 lists *Word Count and Text Length* as its 10th criterion, balanced against conceptual density [32]; Reading A-Z [20] and Asafeer [36] track words and lines per page.
* **Languages:** Both English and Arabic.
* **Evidence of predictive power:** Renaissance includes book length because holding plot and vocabulary across a full novel demands more stamina than a short passage at the same sentence length [7].
* **Tools:** Full-text token counting on EPUB/PDF/plain text.

### 1.9 Visual, Layout, and Print Support

* **What it measures and how it is computed:** Picture-to-text ratio, supplemental pictures vs. essential charts/diagrams, font size, spacing, typography, and glossaries/indexes—scored in Fountas & Pinnell [10], SCASS [12], Arabi21 [32], and Asafeer [36]. MetaMetrics flags non-standard formats with Lexile Codes (`GN` Graphic Novel, `IG` Illustrated Guide, `NP` Non-Prose) [6].
* **Languages:** Both English and Arabic (especially early Arabic letter-form legibility and line spacing).
* **Evidence of predictive power:** Crucial for beginner books, minor for unillustrated adult novels. Automated plain-text scorers cannot measure this without EPUB/PDF layout or publisher metadata.

---

## 2. Existing Readability Formulas and Systems

### 2.1 Classic Mathematical Readability Formulas (English)

Tools such as Readable.com [17], ReadabilityPro [18], and Hemingway Editor [19] compute standard formulas using words ($W$), sentences ($S$), syllables ($Syl$), characters ($C$), and letters per 100 words ($L$):

| Formula | Exact Equation | Output Scale | Key Feature |
| :--- | :--- | :--- | :--- |
| **Flesch Reading Ease** [17] | $206.835 - 1.015(W/S) - 84.6(Syl/W)$ | 0–100 (higher = easier; 60–70 plain) | Sentence length + syllables |
| **Flesch-Kincaid Grade** [17] | $0.39(W/S) + 11.8(Syl/W) - 15.59$ | US Grade Level | Standard general prose |
| **Gunning Fog** [18] | $0.4[(W/S) + 100(\text{Complex}/W)]$ | Years of schooling | Complex = 3+ syllables |
| **SMOG** [18] | $1.0430\sqrt{\text{Polysyllables}\cdot(30/S)} + 3.1291$ | US Grade (~100% comprehension) | Healthcare / safety docs |
| **Coleman-Liau** [17] | $0.0588L - 0.296S_{100} - 15.8$ | US Grade Level | Characters, no syllable counter |
| **ARI** [19] | $4.71(C/W) + 0.5(W/S) - 21.43$ | US Grade Level | Used by Hemingway Editor |
| **New Dale-Chall** [18] | $0.1579(\%\text{Diff}) + 0.0496(W/S) [+ 3.6365\text{ if }\%\text{Diff}>5]$ | US Grade Band | Words outside 3,000-word list |
| **Spache** [17] | Linear mix of $W/S$ and % unfamiliar words | Grades 1–3 | Primary-grade familiar list |

### 2.2 Major English Commercial, School, and Learner Systems

* **Lexile Framework (MetaMetrics):** Continuous `<0L` (`BR`) to `2000L+` scale using sentence length + word frequency, four Early Reading Indicators at `<=650L`, and context codes (`AD`, `NC`, `HL`, `IG`, `GN`, `BR`, `NP`) [1][3][6].
* **ATOS (Renaissance):** Whole-book analyzer using sentence length, word length, TASA vocabulary grade, and book word count, paired with Interest Levels [7][8].
* **Fountas & Pinnell:** Human-leveled `A`–`Z+` gradient built on 10 text characteristics [10].
* **Reading A-Z:** 29 levels (`aa`–`Z2`) combining quantitative metrics (word count, sentence length, word frequency, Lexile range) with qualitative rubrics [20].
* **ETS TextEvaluator:** 100–2000 holistic score plus **8 automated component scores** under 4 cognitive processes (words, sentences, cohesion, discourse) [14].
* **Coh-Metrix / T.E.R.A.:** **5 automated easability components** (narrativity, syntactic simplicity, word concreteness, referential cohesion, deep cohesion) [15].
* **Text Inspector:** 200+ metrics (EVP, AWL, BNC/COCA, `voc-d`, MTLD) producing CEFR `A1`–`C2` plus university grades `D1`–`D2` [16].
* **Graded Reader Scales:** ERF unifies publishers across 50–18,000 headwords in 5 tiers (Early/Mid/Late) [21][22]. Oxford Bookworms runs 250–2,500 headwords (`A1`–`C1`) [23]; Cambridge English Readers runs 250–2,800+ (`Pre-A1`–`C1`) [24]; Penguin Readers runs Starter (150–200 headwords) to Level 7 (`B2+`) [25].
* **CEFR & ACTFL:** Functional "Can-Do" reading proficiency tiers—CEFR `A1`–`C2` [26] and ACTFL `Novice Low`–`Distinguished` [27].

### 2.3 Arabic Readability Systems and Frameworks

* **Miqyas Al Dhad (Alef Education & MetaMetrics):** Lexile-powered standardized MSA reading scale calibrated on 70M+ words, 8,000+ texts, and ~110,000 students across nine Arab countries; its AI Text Analyzer scores morphology, syntax, vocabulary/polysemy, and discourse cohesion to produce a "Dhad Measure" [31].
* **Arabi21 / Hanada Taha Leveling System:** 10-criterion qualitative/quantitative rubric spanning 19 progressive levels [32]; adopted by Kutubee [35], Nahla wa Nahil [34], and We Love Reading [33].
* **I Read Arabic (Little Thinking Minds):** 23 progressive levels mapped to regional outcomes and Early Grade Reading Assessment (EGRA) sub-skills plus genre and STEM/SEL tags [37].
* **Asafeer:** Developmental Arabic library moving from wordless/one-sentence books to chapter books using visual-to-text ratio, sight-word repetition, and genre [36].
* **SAMER (NYU Abu Dhabi):** Multi-level Arabic readability scale, 36,000-word readability-leveled thesaurus, and Google Docs color-coding add-on [38].
* **CEFR-Aligned Arabic Curricula & Learner Tools:** Saudi Arabia's KSGAAL runs the CEFR `A2`–`C1` **Hamza** proficiency test [41]; Qatar Foundation / Rasekh aligns school Arabic literacy to CEFR [42]; Al Jazeera Learning Arabic grades authentic media/general lessons from Introductory to Advanced [43]; Lingualism publishes controlled-vocabulary MSA and dialect readers with staged *tashkeel* removal [44]; ReadNative grades MSA texts by top-1,000 and top-3,000 word coverage [45].
* *Note on classical Arabic equations:* Formulas such as Al-Heeti (1984), Dawood (1977), and OSMAN (2016) live primarily in academic papers and GitHub repos rather than general-web product docs, so their equations belong in the academic/GitHub research tracks.

---

## 3. Matching a Reader's Level to a Book's Level

Six real-world matching approaches help separate **comfortable books** from **slightly harder (stretch) books**:

1. **Common-Scale Rasch Targeting (Lexile & Miqyas Al Dhad):** Reader and book share one scale. MetaMetrics sets the targeted growth range at **`X - 100L` to `X + 50L`** for ~**75% comprehension**; books well below yield **~90%+ comprehension** (comfortable/recreational), while books far above drop toward **~50%** (frustration) [4][5]. Miqyas Al Dhad applies the same model via its *Dhad Reading Proficiency Test* and *Find-a-Book Hub* [31].
2. **Personalized Grade-Level ZPD + Interest Level (ATOS):** Renaissance Star Reading computes a personal **Zone of Proximal Development (ZPD)** (e.g., ATOS `2.6`–`3.6`) paired with Interest Levels (`LY`/`MY`/`UY`) so reading level and age suitability stay independent [8][9].
3. **Vocabulary Coverage (95% / 98% Known-Words Rules):** Widely cited across language-learning sites [21][29][44]: **98% running-word coverage** (~1 unknown word in 50) enables comfortable extensive reading and guessing from context; **95% running-word coverage** (~1 in 20) is the floor for stretch/intensive reading. *Implementation caveat from LingQ:* LingQ reports unknown *unique* words (`<12%` flagged easy), where 15%–20% unique unknown often equals 95%–98% *running*-word coverage—and counting raw inflected forms inflates Arabic unknown rates unless matched on **lemmas or word families** [30].
4. **Headword Ceiling Matching (ERF / Graded Readers):** Matches a learner's known base word-family count directly to standardized headword tiers (50 to 18,000) to hit ~98% coverage automatically [21][22].
5. **Oral Accuracy & Comprehension Bands (Fountas & Pinnell) — and Shanahan's Critique:** F&P defines *Independent* (`95%–100%` for A–K; `98%–100%` for L–Z), *Instructional* (`90%–94%` for A–K; `95%–97%` for L–Z), and *Frustration* (`<90%` / `<95%`) [11]. Shanahan cautions that rigid instructional-level matching lacks strong evidence for accelerating growth; readability scores work better as broad bands adjusted for reader interest and background knowledge [28].
6. **CEFR & ACTFL Band Alignment:** Readers who know their CEFR (`A1`–`C2` or Arabic Hamza `A2`–`C1`) or ACTFL tier can match comfort books to their current band and stretch books one sub-band higher using official cross-walk tables [27] and automated CEFR profilers [16].

---

## 4. Key Takeaways for Scoring Whole Books

* **Score pillars independently:** ETS TextEvaluator (8 components), T.E.R.A. (5 components), and Arabi21 (10 criteria) show why one number hides whether a book's load comes from rare words, tangled syntax, low cohesion, or abstract concepts.
* **Do not treat Arabic like English:** Any Arabic scorer needs morphological lemmatization/segmentation (CAMeL Tools or Farasa), an explicit *tashkeel* density score, and MSA-vs.-dialect classification.
* **Decouple linguistic load from content maturity:** Follow ATOS Interest Levels and Lexile Codes so easier language does not imply a children's book.
* **Combine band scoring with lemma-based coverage:** Pair a holistic band (Lexile/Dhad/CEFR-like) with running-word lemma coverage (`~98%` comfortable, `~95%` stretch) for clear reader-to-book matching.

---

## References

1. MetaMetrics — *The Lexile Framework for Reading*: https://www.metametrics.com/lexile-for-reading/
2. MetaMetrics Partner Help — *Lexile Framework for Reading Overview*: https://partnerhelp.metametricsinc.com/concept/c_lexile_reading_overview.html
3. MetaMetrics (2018) — *Texts and Lexile Measures*: https://metametricsinc.com/wp-content/uploads/2018/07/Texts-and-Lexile-Measures-1.pdf
4. MetaMetrics (2022) — *Lexile Framework for Reading Validity Evidence*: https://partnerhelp.metametricsinc.com/image/Lexile%20Framework%20for%20Reading%20Validity%20Evidence_2022.pdf
5. MetaMetrics — *Lexile Map for Reading*: https://www2.metametricsinc.com/hubfs/Lexile-Map-for-Reading_8.5x11.pdf
6. MetaMetrics (2019) — *Introductory Guide for Publishers and Content Developers*: https://metametricsinc.com/wp-content/uploads/2019/11/Introductory-Guide-for-Publishers-and-Content-Developers-v3.pdf
7. Renaissance Learning — *What Is ATOS?*: https://www.renaissance.com/edword/atos/
8. Renaissance Support — *ATOS Readability Formula for Books*: https://support.renaissance.com/s/article/ATOS-Readability-Formula-for-Books-1752608739177
9. Renaissance Support — *ATOS ZPD (Zone of Proximal Development)*: https://support.renaissance.com/s/article/ATOS-ZPD-Zone-of-Proximal-Development-1752686900158?language=en_US
10. Fountas & Pinnell Literacy — *The F&P Text Level Gradient*: https://www.fountasandpinnell.com/textlevelgradient/
11. Heinemann / Fountas & Pinnell — *Benchmark Assessment Accuracy & Comprehension Criteria*: https://www.heinemann.com/shared/productsupport/e01826/wrs_p47_rev.pdf
12. Achieve the Core — *Text Complexity & SCASS Qualitative Rubrics*: https://achievethecore.org/page/2725/text-complexity
13. Common Core State Standards Initiative — *Appendix A: New Research on Text Complexity (Revised)*: https://www.thecorestandards.org/wp-content/uploads/Appendix-A-New-Research-on-Text-Complexity-revised.pdf
14. ETS — *About TextEvaluator*: https://textevaluator.ets.org/TextEvaluator/Docs/AboutTextEvaluator.pdf
15. Adaptive Literacy / SoLET Lab — *Coh-Metrix T.E.R.A.*: https://soletlab.adaptiveliteracy.com:8443/
16. Text Inspector — *Features, Lexical Profile, AWL & CEFR Level Checker*: https://textinspector.com/features/ ; https://textinspector.com/features/lexical-profile/ ; https://textinspector.com/help/academic-word-list-and-phrases/ ; https://textinspector.com/cefr-level-checker/
17. Readable.com — *Readability Formulas & Flesch-Kincaid*: https://readable.com/readability/readability-formulas/ ; https://readable.com/readability/flesch-reading-ease-flesch-kincaid-grade-level/ ; https://help.readable.com/en/category/readability-formulas-1vylvl4/
18. ReadabilityPro & ReadabilityCheck — *Formula Equations*: https://readabilitypro.io/readability-formulas ; https://readabilitycheck.com/readability-formulas/
19. Hemingway Editor — *Readability Score*: https://hemingwayapp.com/articles/readability/readability-score
20. Reading A-Z (Learning A-Z) — *Leveled Books Overview*: https://www.readinga-z.com/book.php?id=1842
21. Extensive Reading Foundation — *ERF Graded Reader Scale*: https://erfoundation.org/wordpress/graded-readers/erf-graded-reader-scale/
22. Extensive Reading Central — *ERF Grading Levels Chart*: https://er-central.com/ERF/ERF_levels.htm
23. Oxford University Press — *Oxford Bookworms Library*: https://elt.oup.com/catalogue/items/global/graded_readers/oxford_bookworms_library/?cc=de&selLanguage=en&mode=hub
24. Cambridge University Press — *Cambridge English Readers*: https://www.cambridge.es/en/catalogue/readers/collections/cambridge-english-readers
25. Penguin Readers (2019) — *Penguin Readers Handbook*: https://www.penguinreaders.co.uk/wp-content/uploads/2019/09/PR_ReadersHandbook_Main-1.pdf
26. Council of Europe — *CEFR Descriptors Search*: https://www.coe.int/en/web/common-european-framework-reference-languages/cefr-descriptors-search
27. ACTFL — *Assigning CEFR Ratings to ACTFL Assessments*: https://www.actfl.org/assessments/assigning-cefr-ratings-to-actfl-assessments
28. Timothy Shanahan — *Which Text Levels Should We Teach With?* & *Reading Rockets*: https://www.shanahanonliteracy.com/blog/which-text-levels-should-we-teach-with ; https://www.shanahanonliteracy.com/upload/publications/234/pdf/IJA-21.pdf ; https://www.readingrockets.org/blogs/shanahan-on-literacy
29. TortoLingua & Qlango — *95% and 98% Reading Coverage*: https://tortolingua.com/blog/reading-coverage-95-98-explained/ ; https://qlango.com/how-many-words-to-be-fluent/
30. LingQ Community — *Known Words & Unique vs. Running Unknown Percentage*: https://forum.lingq.com/t/proficiency-levels-known-words/2622126 ; https://forum.lingq.com/t/the-percentage-of-unknown-words-indicator-uses-the-wrong-metric-in-my-humble-opinion/28557
31. Miqyas Al Dhad (Alef Education & MetaMetrics) — *Arabic Reading Scale & Text Analyzer*: https://www.miqyasaldhad.com/en/blogs/6afd48d9599d5ad87d08e361 ; https://www.miqyasaldhad.com/en/text-analyzer ; https://www.metametrics.com/press-releases/metametrics-and-alef-education-expand-leadership-of-arabic-literacy-initiative-powered-by-the-lexile-framework-for-reading/
32. Hanada Taha-Thomure — *Arabi21 Arabic Text Leveling System*: https://hanadataha.com/groundbreaking/lveling-system/
33. We Love Reading — *Arab Thought Foundation / Arabi21 Partnership*: https://welovereading.org/we-love-reading-and-the-arab-thought-foundation-partnership/
34. Nahla wa Nahil — *Arabic Leveled Reading Platform*: https://nahlawanahil.com/en
35. Kutubee — *Arabic Leveled Reading Platform*: https://kutubee.com/
36. Asafeer — *Arabic Reading Levels*: https://3asafeer.com/en/levels
37. Little Thinking Minds / I Read Arabic — *23-Level Arabic Program*: https://littlethinkingminds.com/our-product/ ; https://app.ireadarabic.com/en/i-read-in-arabic-home-en/ ; https://solve.mit.edu/solutions/61817
38. NYU Abu Dhabi CAMeL Lab — *SAMER Project & CAMeL Tools Docs*: https://sites.google.com/nyu.edu/samer ; https://www.wam.ae/en/article/hszrbm0t-nyu-abu-dhabi-researchers-develop-large-scale ; https://camel-tools.readthedocs.io/en/latest/overview.html
39. QCRI Arabic Language Technologies — *Farasa Toolkit*: https://alt.qcri.org/farasa/
40. Sketch Engine — *Arabic Text Corpora (arTenTen)*: https://www.sketchengine.eu/corpora-and-languages/arabic-text-corpora/
41. King Salman Global Academy for Arabic Language (KSGAAL) — *Programs, Hamza Test & Falak Corpus*: https://ksaa.gov.sa/en/areas/educational-programs ; https://ksaa.gov.sa/en/initiatives/50923-FALAK-Linguistic-Corpus-Platform ; https://www.arabnews.com/saudi-arabia/king-salman-academy-launches-arabic-language-proficiency-project-2424626
42. Qatar Foundation / Rasekh — *Advancing Arabic Language*: https://rasekh.qa/en/advancing-arabic-language/
43. Al Jazeera — *Learning Arabic*: https://learning.aljazeera.net/ar
44. Lingualism — *MSA Graded Readers & How to Use Graded Readers*: https://lingualism.com/collections/modern-standard-arabic-readers ; https://lingualism.com/blogs/the-lingualism-blog/how-to-use-graded-readers-to-learn-any-language
45. ReadNative — *Arabic Text Difficulty Checker*: https://readnative.org/tools/text-difficulty/arabic/
