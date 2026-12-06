# Arabic vocabulary resources and evidence for the vocabulary dimension

Research for the vocabulary dimension of the Arabic side of the book scorer. Done 6 December 2026 by the GLM worker. This file digs into one question: **what would measure Arabic vocabulary difficulty better than wordfreq surface-form ranks?** It covers lemma-level frequency lists, graded word lists, coverage studies, vocabulary size tests, and evidence on which vocabulary measure predicts Arabic readability. The general dimension background is in [`../difficulty-dimensions.md`](../difficulty-dimensions.md) and is not repeated here.

**Link status in this report:** every link was opened by the researcher unless marked otherwise. "Blocked" means the site refused automated access; where the content was still confirmed through a second open source, that source is named. "UNVERIFIED" means a claim that could not be checked at its source.

---

## 1. Lemma-level Arabic frequency lists

### 1.1 Summary table

| Resource | Unit | Size | Variety | Licence | Download | Status |
|---|---|---|---|---|---|---|
| SAMER Readability Lexicon v1/v2 | lemma, 5 levels | 26,578 / 40,000 lemmas | MSA | NYUAD research-only (no re-share, no change) | click-through on CAMeL page | Loads |
| CAMeL Arabic Frequency Lists | surface word type | 16.1M types / 17.3B tokens (MIX) | CA, DA, MSA, mixed | CC BY-SA 4.0 | GitHub release (TSV) | Loads |
| KELLY Arabic list | word, CEFR level | 8,893 words (A1–C2) | MSA | CC BY-SA 4.0 per Oslo page; CC BY-NC-SA per Wiktionary (conflict, see 1.4) | JSON mirror on GitHub; database at Sketch Engine | Loads |
| Aralex | root and word-pattern; also orthographic n-grams | 40M-token corpus | MSA (news) | "GNU-like" (2010 paper) | 2010 web interface, likely dead — UNVERIFIED | Paper loads |
| Buckwalter & Parkinson frequency dictionary | lemma | 5,000 lemmas from 30M tokens | MSA (written + spoken) | Book (Routledge); full text on Archive.org | Archive.org text | Loads |
| Familiar frequency dictionary (fiction) | lemma | most frequent lemmas of contemporary fiction (271k-word sample of an 8.5M-word population) | MSA fiction | Book (Routledge, 2021) | Purchase; preview PDF free | Loads |
| Sharoff web-corpus 100k list (Leeds) | lemma, English-style definition | ~100,000 words from ~180M tokens | MSA web | Free for research (used by tests) | Leeds / Sketch Engine (Kilgarriff et al. 2011) — UNVERIFIED direct download | Cited by tests that loaded |
| SUBTLEX-AR | word + many psycholinguistic measures | 120M subtitle tokens + 40M news tokens | MSA subtitles | BRM paper; open-access copy via ADDI handle | Handle refused scripts | Paper verified via portals |
| OSIAN | corpus, word lemma + POS annotated | 477,556 articles / 157M words | MSA news | Not stated on ISLRN — UNVERIFIED | Oujda NLP team site (dead link) / CLARIN | ISLRN loads |
| Abu El-Khair corpus | corpus (surface) | >5M articles / 1.5B words / ~3M types | MSA news | Free download | HF mirror + original | HF loads |
| Arabic Gigaword (LDC) | corpus (surface) | ~1.1B tokens (5th ed. news wire) | MSA newswire | LDC paid licence | LDC catalog | Loads |
| ArabicWeb16 | web crawl | ~150M web pages | MSA + dialects | Public crawl | Project site / arXiv paper | Loads |
| Leipzig Arabic corpora | word (surface) | 10K–1M word lists, per-domain web corpora | MSA web | CC BY 4.0 | Leipzig download page | Loads |
| wordfreq (already in our tool) | surface word | uses OpenSubtitles + Wikipedia + other | mixed | MIT (code) | pip | In tool |

### 1.2 SAMER Readability Lexicon — the one resource built for readability

- **What it is:** a leveled readability lexicon for Modern Standard Arabic. Version 1.0 has 26,000 lemmas (26,578 types in the paper's table); version 2.0 expands to 40,000 lemmas. Every lemma carries a readability level from 1 (easiest) to 5 (hardest). Source page: [CAMeL Lab SAMER Readability Lexicon](https://camel.abudhabi.nyu.edu/samer-readability-lexicon/) (loads).
- **How it was built:** a curated word list from a general-purpose corpus of Arabic (half news, half fiction) was scale-graded by frequency of occurrence, then manually annotated in triplicate by language professionals from three regions (Egypt, Syria, Saudi Arabia). From the [SAMER project page](https://sites.google.com/nyu.edu/samer) (loads).
- **Who rated it:** three native-speaker language professionals, one per region. Inter-annotator accuracy between annotator pairs was 51.8–79.2%, but correlations were high (83.9–94.0%). From the paper PDF (loads).
- **Level distribution (v1):** Level I 2,884 types (11% of types, 52% of tokens), Level II 2,379 (9% / 17%), Level III 4,302 (16% / 17%), Level IV 7,515 (28% / 10%), Level V 9,498 (36% / 4%). So the rare half of the lexicon (levels IV–V) is only 14% of running text. From the LREC 2020 paper (loads).
- **Variety:** MSA. Not voweled (lexicon entries are lemmas). Not CEFR: the scale is a five-level school-age (L1) graded reader scale.
- **Licence:** NYUAD research-and-evaluation-only: free download for internal research and evaluation, but **no re-sharing, no modification, no sublicensing**; commercial use requires the NYU Industrial Liaison Office. Full text on the download page (loads). For a personal local tool this is workable; for anything distributed, it is a blocker.
- **How to get it:** download button behind a licence click-through on the [lexicon page](https://camel.abudhabi.nyu.edu/samer-readability-lexicon/). The exact file URL sits behind that click-through and was not extracted (UNVERIFIED beyond the page). The Google Docs add-on repo [CAMeL-Lab/samer-add-on](https://github.com/CAMeL-Lab/samer-add-on) (loads) also ships the lexicon as JavaScript data files (`levels.js.html`, `lex.pos.*.js.html`), so lemma→level mappings are readable from code there.
- **Papers:** Al Khalil, Habash & Jiang 2020, [A Large-Scale Leveled Readability Lexicon for Standard Arabic](https://aclanthology.org/2020.lrec-1.373/) (LREC 2020; loads; [PDF](https://aclanthology.org/2020.lrec-1.373.pdf) loads). Related: a 36k-word readability-leveled thesaurus (Jiang et al. 2020, COLING) and the SAMER simplification corpus with word-level level annotations ([ACL Anthology entry](https://aclanthology.org/2024.lrec-main.1398/) — not opened, UNVERIFIED; [arXiv:2404.18615](https://arxiv.org/abs/2404.18615) loads; [corpus page](https://camel.abudhabi.nyu.edu/samer-simplification-corpus/) loads).
- **Why it helps us:** it is the only Arabic lexicon whose levels were judged by humans against readability, not derived from frequency alone. Mapping our CAMeL lemmas to SAMER levels gives a graded out-of-list measure ("share of lemmas at level 4–5") that is much closer to what a reader knows than a raw frequency rank.

### 1.3 CAMeL Arabic Frequency Lists — the biggest per-variety lists, but surface forms

- **What it is:** four tab-separated frequency lists derived from the CAMeLBERT pretraining data: Classical Arabic (2.4M types / 847M tokens), Dialectal Arabic (6.7M / 5.8B), MSA (11.4M / 12.6B), and a MIX union (16.1M types / 17.3B tokens). Repo: [CAMeL-Lab/Camel_Arabic_Frequency_Lists](https://github.com/CAMeL-Lab/Camel_Arabic_Frequency_Lists) (loads); [LICENSE.txt](https://raw.githubusercontent.com/CAMeL-Lab/Camel_Arabic_Frequency_Lists/main/LICENSE.txt) verified as **CC BY-SA 4.0**.
- **Unit:** surface word types in Arabic script (digits, punctuation and non-Arabic tokens removed). **Not lemmas.** To use them you must lemmatize first (we already run CAMeL lemmatization, so we could also build a *lemma* frequency list from these corpora ourselves).
- **Format:** TSV, `word<TAB>frequency`, downloadable from the repo's [releases](https://github.com/CAMeL-Lab/Camel_Arabic_Frequency_Lists/releases) (loads).
- **Why it helps us:** per-variety rarity. A separate Classical list means a Quran/classical lemma is not scored as "rare" just because it never appears in MSA news; and the CA/MSA frequency ratio of a book's lemmas is itself a register signal.

### 1.4 KELLY Arabic — the CEFR-graded list

- **What it is:** the KELLY project (EU Lifelong Learning, grant 505630) built corpus-based vocabulary lists for nine languages including Arabic, translated between languages; the Arabic list has 8,893 words with CEFR annotations A1–C2. Sources: [Oslo KELLY page](https://www.hf.uio.no/iln/english/about/organisation/text-laboratory/services/kelly.html) (loads), searchable database at [kelly.sketchengine.co.uk](https://kelly.sketchengine.co.uk/) (not opened), JSON mirror [kotoshu/frequency-list-kelly](https://github.com/kotoshu/frequency-list-kelly) (loads; `data/ar.json`, mirror code MIT).
- **Basis:** the 9,000 most frequent words per language from corpora, then expert editing and CEFR level assignment ("after many extra rounds of editing and checking, each word on the new M3 lists was assigned to a CEFR level"). Paper: Kilgarriff et al. 2014, [Corpus-based vocabulary lists for language learners for nine languages](https://doi.org/10.1007/s10579-013-9251-2) (Springer page blocked; verified via the open Gothenburg copy [gup.ub.gu.se/file/165696](https://gup.ub.gu.se/file/165696) and search snippets — UNVERIFIED at Springer itself).
- **Licence conflict:** the Oslo page states the frequency lists are **CC BY-SA 4.0**; [Wiktionary's Arabic frequency list page](https://en.wiktionary.org/wiki/Wiktionary:Frequency_lists/Arabic) (loads) labels the KELLY learner lists **CC BY-NC-SA 2.0** ("incompatible with wiktionary"). Treat KELLY data as non-commercial unless confirmed with the project. UNRESOLVED.
- **Why it helps us:** the only CEFR-graded Arabic word list that can be loaded in code, useful for a learner-known-words set (see §2 and §4).

### 1.5 Aralex — root and pattern frequencies (2010, ageing)

- **What it is:** a lexical database for MSA built from a 40-million-word corpus of online newspapers, analyzed with AraMorph. It gives token frequencies of **roots and word patterns**, type/family sizes of roots and patterns, and bigram/trigram frequencies of orthographic forms, roots and patterns. Paper: Boudelaa & Marslen-Wilson 2010, [Aralex: A lexical database for Modern Standard Arabic](https://doi.org/10.3758/BRM.42.2.481), *Behavior Research Methods* 42(2):481–487 (Springer blocked; author copy [faculty.uaeu.ac.ae](https://faculty.uaeu.ac.ae/s_boudelaa/Boudelaa_Marslen-Wilson_aralex.pdf) loads).
- **Availability:** distributed "under a GNU-like license, allowing people to interrogate it freely online or to download it" from `www.mrc-cbu.cam.ac.uk:8081/aralex.online/login.jsp` (URL as printed in the 2010 paper). That MRC server link is **UNVERIFIED and probably dead**; the modern successor by the same group is SUBTLEX-AR (§1.6).
- **Why it helps us:** the only public source of **root and pattern** frequency. Since Arabic derivational families hang off roots, a root-frequency measure is the Arabic equivalent of a word-family measure — but it is 15 years old and news-only.

### 1.6 SUBTLEX-AR — subtitle frequencies plus psycholinguistic measures (2025)

- **What it is:** a word distributional database for MSA combining a novel 120-million-token movie-subtitle dataset with the 40M-token Aralex newspaper corpus, with lexical-decision analyses. Authors: Boudelaa, Carreiras, Jariya, Perea. *Behavior Research Methods* 57(4), 2025, [DOI 10.3758/s13428-024-02560-8](https://doi.org/10.3758/s13428-024-02560-8) (Springer blocked; verified via the [EHU research portal](https://ekoizpen-zientifikoa.ehu.eus/documentos/67d7f8b8f27852120b65ffd0?lang=en) and the [UAEU portal](https://research.uaeu.ac.ae/en/publications/correction-to-subtlex-ar-arabic-word-distributional-characteristi/), both load; a [Correction](https://link.springer.com/article/10.3758/s13428-025-02899-6) exists). An open-access copy is registered at ADDI (handle `10810/75519` — the handle itself refused scripts).
- **Why it helps us:** subtitle frequencies reflect everyday, spoken-like vocabulary, which fixes the exact failure of news corpora (everyday words look rare). Like all SUBTLEX databases it also carries the kind of covariate stats (contextual diversity) that improve frequency-based difficulty prediction.

### 1.7 Buckwalter & Parkinson frequency dictionary (2011) and Familiar fiction dictionary (2021)

- **B&P:** *A Frequency Dictionary of Arabic: Core Vocabulary for Learners* (Routledge, 2011): the 5,000 most frequent lemmas of a 30-million-word corpus of written and spoken Arabic from across the Arab world. [Routledge page](https://www.routledge.com/A-Frequency-Dictionary-of-Arabic-Core-Vocabulary-for-Learners/Buckwalter-Parkinson/p/book/9780415444347) (loads). A full text scan exists on [Archive.org](https://archive.org/stream/AFrequencyDictionaryOfArabic/A+Frequency+Dictionary+of+Arabic_djvu.txt) (loads). Print-based; machine-usable only via OCR/scraping of that scan (legally grey; UNVERIFIED rights).
- **Familiar:** *A Frequency Dictionary of Contemporary Arabic Fiction* (Routledge, 2021, 194 pp.), by Laila Familiar (NYUAD): the most frequent lemmas of contemporary Arabic fiction, drawn from a 271,121-word stratified sample of an 8.5M-word population of novels that won the Naguib Mahfouz Medal or the International Prize for Arabic Fiction (1996–2016). [Routledge page](https://www.routledge.com/A-Frequency-Dictionary-of-Contemporary-Arabic-Fiction-Core-Vocabulary-for-Learners-and-Material-Developers/Familiar/p/book/9781138590786) (loads); [publisher preview PDF](https://api.pageplace.de/preview/DT0400.9780429956126_A41590793/preview-9780429956126_A41590793.pdf) (loads).
- **Why they help us:** B&P is the classic learner core; Familiar's is the only lemma list whose corpus is **modern fiction**, the exact genre we score. Both are books, not open data.

### 1.8 Raw corpora you can build lemma lists from

- **OSIAN** (Zeroual, Lakhouaja & Goldhahn, WANLP 2019): 477,556 articles, 2,861,944 sentences, ~157M words of international Arabic news; **every word annotated with lemma and POS**, XML format. [ACL paper](https://aclanthology.org/W19-4619/) (loads), [ISLRN record](https://islrn.org/resources/255-977-746-042-1/) (loads). Licence not stated in the ISLRN record — UNVERIFIED; the original host (oujda-nlp-team.net) appears offline.
- **Abu El-Khair corpus** (2016): >5M newspaper articles, >1.5B words, ~3M unique words, XML/SGML. Paper [arXiv:1611.04033](https://arxiv.org/abs/1611.04033); HF mirror [oserikov/arabic_billion_words](https://huggingface.co/datasets/oserikov/arabic_billion_words) (card loads; the mirrored loader script is broken in the HF viewer, raw files still downloadable).
- **Arabic Gigaword Fifth Edition** (LDC2011T11, Parker et al.): ~1.1B tokens of MSA newswire. [LDC catalog](https://catalog.ldc.upenn.edu/LDC2011T11) (loads). Paid LDC licence — not practical for us.
- **ArabicWeb16**: a public crawl of ~150M Arabic web pages covering MSA and dialects, used as the basis of the UAEMC large-corpus work ([Elmadani et al. 2022, arXiv:2201.09227](https://arxiv.org/abs/2201.09227), loads; project site via [qamus.org/corpus.htm](http://qamus.org/corpus.htm), loads).
- **Leipzig Corpora Collection, Arabic**: free downloadable word frequency lists (10K–1M) per corpus, CC BY 4.0 per [Wiktionary's summary](https://en.wiktionary.org/wiki/Wiktionary:Frequency_lists/Arabic) (loads); [Leipzig Arabic download page](https://wortschatz.uni-leipzig.de/en/download/Arabic) found in search (not opened; UNVERIFIED).
- **Sketch Engine / Lexical Computing**: the largest commercial Arabic corpus (7.5B words; ArTenTen2018), sells enriched frequency lists; free samples in XLS/CSV. [Lexical Computing page](https://www.lexicalcomputing.com/arabic-word-frequency-list-for-download/) (loads). ArTenTen2018 frequency lists are what LexArabic sampled from (§4).

---

## 2. Graded and CEFR word lists for Arabic

| List | Levels | Basis | Size | Usable in code? |
|---|---|---|---|---|
| KELLY Arabic | CEFR A1–C2 | corpus frequency + expert CEFR assignment + translation across 9 languages | 8,893 words | Yes: JSON mirror (§1.4) |
| SAMER Readability Lexicon | 5 school-age levels (L1 readers) | corpus frequency pre-annotation + triplicate manual annotation by professionals | 26,578 / 40,000 lemmas | Yes, via download page or add-on data files (§1.2) |
| SAMER Readability-leveled Thesaurus | same 5 levels | Arabic WordNet synonyms graded by lexicon level | 36k words | Via COLING 2020 paper/tool (UNVERIFIED direct data) |
| Arabi21 / Taha leveling framework | book levels (19 in BAREC's adaptation) | expert criteria for children's literature; 9,000+ books leveled | books, not words | No word list — it grades texts, not vocabulary |

- **KELLY** is the only true CEFR list. Note its Arabic levels were assigned in a translation-anchored multilingual project, not from Arabic learner corpora — treat A1–C2 labels as approximate.
- **SAMER's 5 levels** are not CEFR; they are a graded-reader scale for school-age native speakers (curriculum texts, grades 1–12 plus post-secondary fiction). For adult learners they still order words by difficulty, but level 1 is not "A1".
- **Arabi21**: the Arab Thought Foundation's framework (Hanada Taha), used to level 9,000+ children's books; BAREC's annotation guidelines adapt it to 19 fine levels (Elmadani et al.; [annotation guidelines paper](https://arxiv.org/html/2410.08674v2), loads). It is a book/text leveling scheme, not a vocabulary list, but it is the standard behind BAREC's labels — the thing our Arabic weights are fitted to.
- **Ech-Charfi's lemma list** (2024): a cleaned, lemma-defined vocabulary list derived from the Sawalha Arabic Internet Corpus (hosted at Leeds), built specifically for vocabulary testing (see §4). Available via his papers/works — direct download UNVERIFIED.
- No English-Vocabulary-Profile-style "Arabic Vocabulary Profile" (per-CEFR-level word knowledge framework) was found; it does not appear to exist.

---

## 3. Coverage studies: how many words does an Arabic reader need?

| Study | Corpus / unit | 95% coverage | 98% coverage | Notes |
|---|---|---|---|---|
| Masrai & Milton 2016 | ~large web corpus, **lemmatised** (English-style lemma) | ~9,000 lemmas | ~14,000 lemmas | JALLR 3(1), abstract verified (loads) |
| Ech-Charfi 2023 | Landau (1959) small MSA prose corpus | ~80% at 2,000 words | not reported | JALCS 6(3) (loads) |
| Nation (English, for contrast) | English corpora, word families | 4,000–5,000 families | 8,000–9,000 families | quoted in Familiar's dictionary and Masrai & Milton |

- **Masrai & Milton (2016), "How Different Is Arabic from Other Languages? The Relationship Between Word Frequency and Lexical Coverage"** ([JALLR page, loads](http://jallr.com/index.php/JALLR/article/view/213)): "the most frequent 9,000 lemmatised words provide approximately 95% coverage, and 14,000 words give nearly 98% coverage". Coverage was computed on **lemmas**, defined English-style (headword + most frequent inflections). The authors explicitly warn that this lemma definition "is probably more relevant to European languages than to Arabic and if this was changed it would significantly change the results" — i.e. on root/word-family counts, Arabic would need *fewer* units, on surface forms *many more*.
- **Ech-Charfi (2023), "Word Frequency and Lexical Coverage in English and Arabic"** ([JALCS 6(3), free PDF](https://revues.imist.ma/index.php/JALCS/article/download/40232/20768), loads): on a small Landau (1959) corpus, the top 2,000 words cover ~80%, similar to English; the paper's main contribution is a careful discussion of why token/type/lemma/word-family all break down in Arabic.
- **Native-speaker vocabulary size** (Masrai & Milton 2019, *Language Learning Journal* 47(5):519–536, DOI 10.1080/09571736.2016.1258720; publisher blocked, accepted manuscript at [Cronfa/Swansea](https://cronfa.swan.ac.uk/Record/cronfa31587/), loads): educated native speakers know about **25,000 words** on their checklist test; acquisition accelerates in adolescence, which the authors attribute to Arabic's regular morphological derivation. For comprehension targets, they note English comparisons (8,000–9,000 word families for 98% written English).
- **Gap:** no Arabic coverage study counts **word families or roots**; every number above is lemma-based or surface-based. No study measures coverage on whole books, or on Classical vs MSA separately. Ech-Charfi's tests work (§4) are the ongoing attempt to fix the "what is a word in Arabic" problem.

**Implication for us:** our current English-derived band ("95% of tokens known = comfortable") needs Arabic-specific numbers. If we count CAMeL lemmas, comfortable reading likely requires knowing on the order of 9,000+ of the most frequent lemmas (Masrai & Milton), not 3,000–5,000 as in English. Mapping a reader's known-lemma set onto the SAMER levels or KELLY bands is a more robust route than raw rank thresholds.

---

## 4. Arabic vocabulary size tests (for our in-tool test)

| Test | Format | Items / bands | Word source | Validation |
|---|---|---|---|---|
| Arabic-Lex (Masrai & Milton 2019) | yes/no checklist, guessing-adjusted | 50 bands of 1,000 words; sampling 1:500 (100 words) | Sharoff web-corpus 100k lemma list (Leeds/Kilgarriff) | 339 native Saudi learners; ~25,000 words for educated natives |
| LexArabic (Alzahrani 2023) | LexTALE-style yes/no | 90 items: 60 words + 30 nonwords, from six frequency bands | ArTenTen2018 frequency lists | 260 L1+L2 speakers; α > .90; IRT refinement; correlates with objective measures |
| Arabic VST (Ech-Charfi 2024) | 4-option multiple choice (Nation–Beglar style) | 140 items from 14 frequency bands; same-band distractor definitions | Sawalha Arabic Internet Corpus list, lemma-refined | pilot distinguishes proficiency levels; frequency effect "noticeable but not decisive" |
| Arabic Lexicon Project (Boudelaa et al., BRM) | lexical decision norms (not a self-test) | 10,000 MSA words + 10,000 nonwords; 604 L1 speakers (+ L2 subset) | MSA | [DOI 10.3758/s13428-026-03115-9](https://link.springer.com/article/10.3758/s13428-026-03115-9) (Springer blocked; PubMed record [42463598](https://pubmed.ncbi.nlm.nih.gov/42463598/) blocked; details UNVERIFIED beyond title/abstract snippets) |

Details and sources:

- **Arabic-Lex / the Masrai–Milton test** ([Cronfa manuscript](https://cronfa.swan.ac.uk/Record/cronfa31587/Download/31587__17862__2d63b703d547413eb953ae409fc9ab79.pdf), loads; published as *Language Learning Journal* 47(5), 2019): a written receptive **checklist (yes/no)** test sampling the first 50 × 1,000-word frequency levels at 1:500, adjusted for guessing; maximum score 50,000 words. Rejected B&P's dictionary as a source because 5,000 lemmas is too small. Scores: educated natives ≈ 25,000 words. The authors recommend a "more encompassing definition of the lemma" for future Arabic tests.
- **LexArabic** (Alzahrani, *Behavior Research Methods* 2023, [DOI 10.3758/s13428-023-02286-z](https://link.springer.com/article/10.3758/s13428-023-02286-z); Springer blocked — verified through ResearchGate/author-website snippets, UNVERIFIED at source): a LexTALE-inspired quick receptive test; 30 words initially sampled from ArTenTen2018 frequency bands, refined by IRT to a final **90 items (60 words, 30 nonwords)** across six bands; reliability α > .90; validated on 260 L1 and L2 speakers against objective and subjective proficiency measures. The author's site ([alaaalzahrani.github.io](https://alaaalzahrani.github.io/), loads) lists the publication.
- **Arabic Vocabulary Size Test** (Ech-Charfi, 2024, *International Journal of Arabic Linguistics* 10(1), [DOI 10.34874/PRSM.ijal-vol10.47599](https://revues.imist.ma/index.php/IJAL/article/view/47599), loads; note the journal page carries spam text but the article content loads): modelled on Nation & Beglar (2007); 140 items from **14 frequency bands**, four definition options drawn from the same band; the underlying list is the Sawalha Arabic Internet Corpus list (Leeds) with an explicit Arabic lemma definition and undesirable items removed. Piloting: differentiates proficiency levels, but group means do not fall monotonically from high- to low-frequency bands — frequency alone does not decide difficulty.
- **Methodological relative:** Masrai 2022, "The Development and Validation of a Lemma-Based Yes/No Vocabulary Size Test" (SAGE Open 12(1), [DOI 10.1177/21582440221074355](https://journals.sagepub.com/doi/10.1177/21582440221074355); SAGE blocked — abstract verified via [ERIC EJ1348496](https://eric.ed.gov/?id=EJ1348496), loads): a lemma-based yes/no test, but for **L2 English** taken by Arabic-L1 participants. Useful as the design template for a lemma-band yes/no test.
- **What this means for our in-tool test:** the field has converged on (a) sample words from fixed-width frequency bands of a big lemma list, (b) yes/no with pseudo-words to correct for guessing (LexArabic) or same-band multiple-choice definitions (Ech-Charfi), and (c) explicit, stated lemma definitions, since Arabic tests otherwise blur lexicon with morphology. Our test should state which lemmatizer's lemma inventory it samples from (CAMeL's, to match the scorer) and use SAMER/KELLY bands for interpretation.

---

## 5. Which vocabulary measure predicts Arabic readability best?

Evidence from feature studies, most recent first:

- **Piñeros Liberato, Alhafni, Al Khalil & Habash 2024, [Strategies for Arabic Readability Modeling](https://arxiv.org/abs/2407.03032)** (ArabicNLP 2024; loads; [HTML full text](https://arxiv.org/html/2407.03032v1) loads): at the **word level**, they compare four labeling models — MLE, **lexicon lookup** (SAMER lexicon via CAMeL lemma+POS disambiguation), **frequency-based labeling**, and BERT token classification. No single model wins; a cascade combining them reaches macro F1 86.7 (word) and 87.9 (fragment). Their error analysis of the lexicon model attributes 31% of errors to morphological disambiguation/lemmatization mistakes and 11% to words missing from the lexicon — i.e. the *lexicon* measure itself is good; **lemmatization quality is the weak link**.
- **Al Khalil, Habash & Jiang 2020 (SAMER lexicon paper)** (loads): "the intuition that frequency correlates with readability is substantiated to a degree" — the average human readability level rises monotonically with frequency rank, but the trend is noisy, and the paper's stated motivation is the **pitfalls of frequency-based readability approaches**; regional/dialect differences push some words against the frequency grain. This is direct evidence that raw frequency is a weaker vocabulary measure than judged level.
- **Saddiki, Habash, Cavalli-Sforza & Al Khalil 2018, [Feature Optimization for Predicting Readability of Arabic L1 and L2](https://aclanthology.org/W18-3703/)** (NLP-TEA; [PDF](https://aclanthology.org/W18-3703.pdf) loads): the largest Arabic readability feature study (L1: 27,688 docs / 6.9M tokens; L2: 576 docs). Their vocabulary-relevant features live in FEAT_Morph (lemma types per token, morpheme counts) and FEAT_LM (perplexity of words, morphemes, lemmas, POS, lemma-POS mix, computed per level). Subset comparison: raw/shallow features alone (FEAT_Raw_Base) reach only 50.0% accuracy on L2, while the full Raw+Morph+Syn Base+LM set reaches 72.4% (L1: 94.8%). No single vocabulary statistic dominates; **lemma-level and per-level LM features add most of the gain over surface counts**.
- **BAREC (Elmadani, Habash & Taha-Thomure 2025, [arXiv:2502.13520](https://arxiv.org/abs/2502.13520), ACL Findings; loads)**: benchmarks on 19 levels; models are fine-tuned Arabic BERTs over input variants — raw words, lemmas (CAMeL), D3Tok (segmented clitics), D3Lex — all dediacritized. This corpus is what our Arabic weights are fitted on; its levels follow the Taha/Arabi21 criteria ([annotation guidelines](https://arxiv.org/html/2410.08674v2), loads), and annotation agreement was QWK 81.8% among native Arabic-speaking educators. The variants experiment is evidence that **how words are segmented/lemmatized changes measured difficulty**, not that any one vocabulary statistic is decisive.
- **OSMAN (El-Haj & Rayson 2016, [LREC](https://aclanthology.org/L16-1038/), loads)**: a Flesch/Fog-style metric using syllable counts (with Mishkal-added diacritics) and a "Faseeh" script factor; validated only by correlation with English formulas on 73,000 UN sentences (Spearman .329 in Saddiki's comparison). Word length / syllables, not vocabulary rarity.
- **Earlier surface formulas:** Al-Khalifa & Al-Ajlan 2010, "Automatic readability measurements of the Arabic text: an exploratory study" (*Arabian Journal for Science and Engineering*; not open — verified only through citations in [Saddiki 2018](https://aclanthology.org/W18-3703.pdf) and the [2024 modeling paper](https://arxiv.org/html/2407.03032v1), UNVERIFIED at source): sentence length + word length + letter counts, 150 school texts, 77.8% accuracy. Al Tamimi et al. 2014 (1,196 docs, 83.2%) and Nassiri et al. 2017 (90.5% F-score) add POS and morphology to surface features (figures via Saddiki's Table 1, loads).
- **Nassiri, Cavalli-Sforza & Lakhouaja 2023, [Approaches, Methods and Resources for Assessing the Readability of Arabic Texts](https://doi.org/10.1145/3571510)** (*ACM TALLIP* 22(4); ACM blocked; an open mirror PDF was readable — loads): survey confirming the progression from surface formulas to morphology, lemma and LM features, and the scarcity of Arabic readability resources.

**What the evidence supports, ranked by usefulness to us:**

1. A **judged lexicon level** (SAMER) beats raw frequency as a per-word difficulty signal; its practical ceiling is set by lemmatization errors (~31% of word-level model errors) and lexicon coverage (11%).
2. **Mean lemma rarity / LM perplexity over lemmas** adds real signal beyond surface counts, especially when computed per difficulty level (Saddiki 2018).
3. **Raw surface-frequency and length features alone are weak** for Arabic (50% L2 accuracy in Saddiki's ablation) — consistent with our own finding that wordfreq surface ranks barely track BAREC (rho ≈ 0.1).
4. **Coverage-style measures** (share of lemmas outside the top N, or at SAMER levels 4–5) are the Arabic analog of Dale–Chall; no published study directly tests them against BAREC-style labels, so this is our own bridge to fit.

---

## Most useful for us

1. **SAMER Readability Lexicon v2 (40k lemmas, 5 levels)** — replace wordfreq ranks with judged levels: map CAMeL lemmas to levels 1–5 and score books by share of level-4/5 lemmas and mean level; the licence allows research use but forbids redistribution ([download page](https://camel.abudhabi.nyu.edu/samer-readability-lexicon/)).
2. **Masrai & Milton's coverage numbers (9,000 lemmas ≈ 95%, 14,000 ≈ 98%)** — the only measured Arabic-specific coverage thresholds; use them to set the comfortable/stretch bands for the known-lemma coverage measure instead of English numbers ([JALLR abstract](http://jallr.com/index.php/JALLR/article/view/213)).
3. **CAMeL Arabic Frequency Lists (CC BY-SA 4.0, CA/DA/MSA/MIX TSVs)** — the only large, freely licensed, per-variety lists; build a lemma-frequency backbone from them (or at least use the CA list to stop scoring Classical words as rare) ([GitHub](https://github.com/CAMeL-Lab/Camel_Arabic_Frequency_Lists)).
4. **KELLY Arabic CEFR list (8,893 words, A1–C2, JSON mirror)** — the only graded learner list usable in code; it defines a learner "known words" set for coverage and for the reader-facing vocabulary test, pending licence confirmation ([mirror](https://github.com/kotoshu/frequency-list-kelly)).
5. **The Arabic test designs (LexArabic's 90-item banded yes/no; Ech-Charfi's 140-item 14-band VST)** — ready-made blueprints for our in-tool Arabic vocabulary test: sample CAMeL lemmas from fixed frequency bands, mix in pseudo-words for guessing correction, and band words the same way the scorer does ([LexArabic DOI](https://link.springer.com/article/10.3758/s13428-023-02286-z), [AVST](https://revues.imist.ma/index.php/IJAL/article/view/47599)).

Also worth grabbing when licence questions are settled: **SUBTLEX-AR** (subtitle + news frequency with contextual diversity, Boudelaa et al. 2025) as a modern, spoken-language frequency source, and **Familiar's fiction dictionary** as a genre-matched check list.
