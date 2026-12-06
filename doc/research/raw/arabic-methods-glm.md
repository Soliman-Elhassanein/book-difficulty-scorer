# Arabic methods and evidence: syntax without punctuation, tashkeel, register, and Arabic LMs

Raw research report for the Arabic scorer. Worker: GLM (Mistral Vibe), task `task_4ad58ed840b4`.
This builds on [../difficulty-dimensions.md](../difficulty-dimensions.md) and does not repeat it except where new numbers apply.

**How to read the links.** I opened every link marked **loaded**. Links the publisher blocked for scripts are marked **blocked** (the paper exists and the abstract came from the search index, but I could not open the page myself). Anything I could not confirm beyond a snippet is marked **UNVERIFIED**.

## The short answer

1. **Sentence segmentation without punctuation is now a solved-enough problem.** ARASEG (EMNLP Findings 2026) is a new 1.45M-token benchmark built for exactly our case; a fine-tuned CAMeLBERT reaches 90.7 F1 with all punctuation and paragraphs removed, and beats every LLM they tested. Punctuation alone is a poor guide in Arabic: 39% of ARASEG's sentence boundaries carry no sentence-final punctuation.
2. **Syntax helps readability beyond sentence length, but modestly.** In the BAREC shared task, adding CamelParser dependency graphs to a BERT baseline raised blind-set QWK from 81.5 to 84.3. But Saddiki et al. 2018's ablation says plain syntactic features alone are the weakest feature class; language-model perplexity on lemmas and morphemes was the strongest add-on.
3. **What actually won BAREC 2025:** morphological segmentation (D3Tok) + Arabic PLM ensembles + ordinal-aware losses + imbalance handling. Not n-grams, not GNNs, not LLMs, not extra data.
4. **Tashkeel evidence still splits by reader.** Diacritics help learners and children decode; for skilled adults they cost first-pass time but help later sentence processing. Two 2022/2024 partial-diacritization papers give us a computable "unresolved ambiguity" measure: diacritize each word with and without right context and mark words where the two readings differ.
5. **Register: Classical Arabic measurably costs reading effort.** A 2025 eye-tracking study found CA text draws ~30% more fixations and longer gaze than MSA, and readers' sensitivity to readability levels flattens in CA. Tools exist to detect CA vs MSA (95.5% accuracy with a character-based PPM classifier) and dialect-vs-MSA (CAMeL DID, NADI).
6. **No study ties dialect share or classical share to a numeric difficulty score for learners.** That gap is still ours to fill; the JEMR eye-tracking result is the closest evidence.

---

## 1. Sentence structure without relying on punctuation

### 1.1 Why punctuation fails in Arabic

ARASEG ([Elkholy et al., Findings of EMNLP 2026](https://aclanthology.org/2026.findings-emnlp.1163.pdf), **loaded**) quantifies the problem:

- **39% of the 121,623 sentence boundaries in ARASEG are "word-based"**: no sentence-final punctuation at all. In poetry 88% of boundaries are word-based, in education 59%, in religion 40%.
- Punctuation is unreliable even when present. Segmentation precision by mark (share of occurrences that mark a true sentence boundary): period 82.9% overall but only 15.5% in religious text; comma 18.6% overall, 100.0% in religion; `..` 41.9%; `;` 70.0%. A period in a classical or religious book is simply not the same signal as a period in Wikipedia.
- Arabic prose links clauses with `wa` "and", `fa` "so", `thumma` "then" instead of punctuation, so boundaries are less explicit than in English. Their Lexical-Boundary baseline (predict a boundary after words that often start sentences) gets some boundaries with no punctuation at all (F1 32.9-55.5 depending on setting).
- Modern punctuation entered Arabic late, so historical and literary texts "contain little to no punctuation". This is the direct answer to our "classical books have few full stops" problem.

Earlier clause-level work exists (Ameur et al. 2008 and Keskes et al. 2012 on clause segmentation; Mekki et al. 2022 on Tunisian segmentation), all cited in the ARASEG paper. I did not verify those separately.

### 1.2 How to segment unpunctuated Arabic: what works

ARASEG results (macro document-level F1, test set; full table in the paper):

| System family | No punctuation, no paragraphs | With punctuation + paragraphs | Average |
|---|---|---|---|
| Punctuation rules (Punkt, SpaCy, PySBD) | ~6.8 (nothing to find) | 63.1-65.2 | 42-43 |
| SaT (multilingual self-supervised segmenter) | 53.0 | 66.8 | 61.3 |
| Best LLM (Gemini-3.1-Pro) | 75.3 | 76.6 | 75.2 |
| Flattened dependency-parser trees | 76.5 | 82.8 | 83.2 |
| **Fine-tuned CAMeLBERT-MSA** | **85.9** | **95.2** | **90.7** |

Takeaways for us:

- A small fine-tuned encoder beats every LLM, including under the hardest condition (all punctuation and layout removed). This is cheap to run on a whole book.
- Their parser-based trick also works: train a biaffine parser over whole documents with an artificial document-root, then cut sentences at subtree boundaries. Flattened trees beat full trees.
- Word-based boundaries (no punctuation cue) are the hard part everywhere: even CAMeLBERT drops from ~96 to ~60 F1 on word-based boundaries only (Table 6 in the paper).
- Poetry is the one genre where Gemini beat CAMeLBERT.

Corpus details (for the resource table): ARASEG, 2,187 documents / 48,250 paragraphs / 121,623 sentences / 1.45M tokens, eight genres (children, education, literature, media, poetry, politics, religion, wiki), built from CAMeL Treebank and BAREC plus the full Quran, ~45K tokens of Old Testament and ~45K of New Testament. Sentence boundaries are word-level labels; for Quran/OT/NT/poetry, verse boundaries serve as sentence boundaries. Code, data, models: [github.com/mbzuai-nlp/araseg](https://github.com/mbzuai-nlp/araseg) (**loaded** via paper footnote; I did not open the repo). Licence: not stated in what I read — check the repo before shipping anything derived from it.

### 1.3 Parsers and treebanks: accuracy, including on classical or child text

| Resource / parser | What it is | Key numbers | Link (status) |
|---|---|---|---|
| **UD Arabic-PADT** | Prague Arabic Dependency Treebank converted to UD; newswire (Agence France Presse) | Basis for Stanza's Arabic models; genre: news | [universaldependencies.org/treebanks/ar_padt](https://universaldependencies.org/treebanks/ar_padt/index.html) (**loaded**); [GitHub](https://github.com/UniversalDependencies/UD_Arabic-PADT) (**loaded** via search result) |
| **Stanza** (Qi et al. 2020) | Neural UD pipeline; end-to-end scores on the Arabic PADT test set (v1.5.1 models, UD 2.12, with charlm) | UAS 92.52, LAS 92.18 (row "Arabic PADT" in the performance table) | [stanfordnlp.github.io/stanza/performance.html](https://stanfordnlp.github.io/stanza/performance.html) (**loaded**); paper: [aclanthology.org/2020.acl-demos.14](https://aclanthology.org/2020.acl-demos.14.pdf) |
| **CamelParser2.0** (Elshabrawy et al., ArabicNLP 2023) | CAMeL Tools morphological disambiguation + biaffine dependency parser, CATiB representation; described as "state-of-the-art dependency parser for Arabic" | Used to parse BAREC-TB and by the Syntaxa shared-task system | Cited in papers I loaded; I did not open the paper itself (URL: [aclanthology.org, ArabicNLP 2023, pp. 170-180](https://aclanthology.org/2023.arabicnlp-1.14/), **UNVERIFIED** exact ID) |
| **CamelParser2.1** (Adel et al. 2026) | Adds projective multi-root decoding; trained on PATB+CamelTB+BAREC-TB | **95.5 LAS gold-tokenized, 95.0 LAS from raw text** on BAREC-TB test | [BAREC-TB paper](https://aclanthology.org/2026.arabicnlp-main.9.pdf) (**loaded**) |
| **CATiB** (Habash & Roth 2009) | Dependency scheme from traditional Arabic grammar: 6 POS tags, 8 relations, including IDF (idafa possessor→possessed) and SBJ/TPC (nominal-sentence roles) | The scheme BAREC-TB annotates in | Described in the BAREC-TB paper (**loaded**) |
| **PATB** (Penn Arabic Treebank) | 628K words of news, phrase structure, converted to CATiB and UD | Avg 31.9 words/sentence; 100% "Advanced" readership | BAREC-TB paper (**loaded**) |
| **CamelTB** (Habash et al. 2022) | Multi-genre CATiB-style treebank of **Classical Arabic and MSA** | 187K words; 56% Advanced, 44% Specialized; 14.1 words/sentence | BAREC-TB paper (**loaded**) |
| **BAREC-TB** (Elmadani et al., ArabicNLP 2026) | First treebank of Arabic children's literature/educational text, CATiB scheme | 156K words, 320 docs, 15,383 sentences; IAA 96.3 UAS / 95.1 LAS; see below for parsing benchmark | [aclanthology.org/2026.arabicnlp-main.9](https://aclanthology.org/2026.arabicnlp-main.9/) (**loaded**) |
| **ArPoT** (Al-Ghamdi et al. 2021) | Arabic Poetry Treebank | cited as source of ARASEG's poetry conventions | **UNVERIFIED** (cited only) |
| **Quranic Arabic Corpus / EQTB** | Dependency treebank of the Quran; a 2025 "Extended Quranic Treebank" adds multi-layer hybrid annotation | "classical Arabic has only one treebank" before this — the Quran one | [ResearchGate: EQTB](https://www.researchgate.net/publication/394337169_A_Complete_Multi-Layered_Quranic_Treebank_Dataset_with_Hybrid_Syntactic_Annotations_for_Classical_Arabic_Processing) (**blocked**; abstract + snippet read); Data in Brief 62 (2025) 111940 |

The BAREC-TB parsing benchmark answers "how accurate are parsers on non-news Arabic": with supervised training that mixes PATB+CamelTB+BAREC-TB, CamelParser2.1 hits 95.5 LAS (gold tokenization) on children's text. LLMs without training data are far behind: zero-shot LAS on the same test set was Gemini 76.0, GPT 57.6, Llama-4-Scout 28.1, Fanar-2 15.9; with 10 retrieved in-context examples they climb to 92.9 / 88.9 / 77.2 / 72.0. So parsing is a solved step for MSA and children's text, and retrieval-augmented LLM parsing is workable but weaker; **I found no published LAS for classical prose specifically** (CamelTB contains Classical Arabic, so CamelParser has seen it in training, but no classical-prose-only score is reported in what I read).

Two annotation facts that matter for classical books:

- BAREC-TB annotators report they **could not rely on punctuation, line breaks, or layout** even in children's texts; educational formats use punctuation instructionally (fill-in-the-blanks, matching, comic panels). Grammar, not layout, drove their decisions.
- The MDPI 2026 morphosyntactic-analyzer study ([below](#4-register)) found **cross-register transfer is asymmetric and hard**: models trained on Classical Arabic fail on modern named entities and punctuation when applied to MSA, and fine-grained XPOS tags do not transfer across registers even after fine-tuning. Expect morphology and parsing quality to drop on classical books.

### 1.4 Dependency distance and parse depth in Arabic

- **BAREC-TB vs PATB vs CamelTB on tree shape** (Elmadani et al. 2026, **loaded**): children's text has shallower, less dense trees; PATB (news) has the longest depth tail; CamelTB sits between. Only 8% of unique subtree structures appear in all three treebanks, yet those shared structures cover 90-93% of all subtree tokens — a small common core of Arabic syntax plus genre-specific tails. Tree depth, breadth and max branching are their comparison measures; the paper plots readability level against them (BAREC-TB concentrated at low depth and low readability, PATB at high both).
- **Mean dependency distance (MDD)**: the cross-linguistic MDD literature includes Arabic treebanks (Arabic is one of the 20+ languages in the "Dependency Distance as a Metric of Language Comprehension Difficulty" tradition: adjacent dependencies ~50% of links across languages, including Arabic). I could not open the canonical paper ([ResearchGate](https://www.researchgate.net/publication/273459859_Dependency_Distance_as_a_Metric_of_Language_Comprehension_Difficulty) **blocked**), so treat the exact Arabic MDD value as **UNVERIFIED**. A PACLIC 2022 paper (**loaded** via [ACL PDF](https://aclanthology.org/2022.paclic-1.10.pdf) search hit, not fully read) warns that MDD measured on enhanced UD is systematically larger than on basic UD — pick one representation and stay with it.
- **Parse depth as a readability feature exists already**: Saddiki et al. 2018's 146-feature set includes "average parse tree depth for sentences in a document" and dependency n-gram language models (see §2.3).

### 1.5 Idafa chains, nominal vs verbal sentences, wa- coordination

- **Idafa**: CATiB has a dedicated IDF relation (possessor → possessed head). BAREC-TB counts IDF among its eight relations, so idafa-chain length is computable from any CATiB-style parse: follow IDF edges headward and measure chain depth per noun phrase. Attia et al. (LREC 2016) annotate idafa structure explicitly ([aclanthology.org/L16-1567](https://aclanthology.org/L16-1567.pdf), **not opened**; UNVERIFIED beyond the title/abstract index).
- **Nominal vs verbal sentences**: CATiB marks this structurally (SBJ/TPC/PRD vs verb-headed trees). Two older ML/transducer papers classify the distinction directly: "Distinguishing Nominal and Verbal Arabic Sentences: A Machine Learning Approach" ([ResearchGate](https://www.researchgate.net/publication/322530655_Distinguishing_Nominal_and_Verbal_Arabic_Sentences_A_Machine_Learning_Approach), **blocked**) and "Parsing Arabic Nominal Sentences with Transducers" ([Computación y Sistemas / SciELO](https://www.scielo.org.mx/scielo.php?script=sci_arttext&pid=S1405-55462017000400647), **not opened**). Neither is needed if we parse: nominal-sentence share falls out of the parse.
- **wa- chains**: no paper found that measures wa-coordination chain length as a difficulty feature. The closest evidence: ARASEG's Lexical-Boundary baseline works precisely because Arabic sentences so often begin with conjunctions, and ARASEG's authors name `wa`/`fa`/`thumma` as the substitute for punctuation. A "words since last sentence-internal boundary" or "run of PRT tokens with wa-" measure would be a reasonable novel feature; it has no published track record. Treat it as our own experiment.

### 1.6 Studies tying Arabic syntax measures to readability

- **Syntaxa at BAREC 2025** (Bahloul, [aclanthology.org/2025.arabicnlp-sharedtasks.35](https://aclanthology.org/2025.arabicnlp-sharedtasks.35.pdf), **loaded**): AraBERTv2 + a 4-layer GNN over CamelParser2.0 dependency graphs (word-level node merging for clitics), CORAL + QWK losses. Blind-set QWK **84.3 vs 81.5** for the same BERT without syntax; internal test 83.7 vs 80.2. Exact 19-class accuracy was slightly *lower* with syntax — the gain is in ordinal calibration, i.e. big misses become near misses. Code: [github.com/ahmedehabb/BERTnParse](https://github.com/ahmedehabb/BERTnParse).
- **Saddiki et al. 2018 ablation** (§2.3 below): syntactic features *alone* were the weakest class they tested (78.0% L1 accuracy, below the raw baseline's 79.3%). Syntax helps when added to lexical/morphological/LM features, not by itself.
- **BAREC-TB** correlates tree-shape distributions with readability level distributions across three treebanks (§1.4) but stops short of a predictive model.

---

## 2. What actually predicted Arabic difficulty: BAREC 2025, SAMER, DARES, feature studies

### 2.1 The BAREC Shared Task 2025 overview

Source: Elmadani, Alhafni, Taha-Thomure, Habash, "BAREC Shared Task 2025 on Arabic Readability Assessment" ([aclanthology.org/2025.arabicnlp-sharedtasks.34](https://aclanthology.org/2025.arabicnlp-sharedtasks.34.pdf), **loaded**, full text).

- 22 teams registered, 17 system papers, 6 tracks (sentence/document × strict/constrained/open). New blind test set: 100 docs / 3,420 sentences.
- Baselines (QWK, sentence-level strict): AraBERTv02+Word+CE 80.5 → AraBERTv2+D3Tok+CE 81.5 → AraBERTv2+D3Tok+Regression 84.6. So **morphological segmentation into clitic tokens (D3Tok) and an ordinal/regression loss each buy about a point or more**.
- Organizers' conclusion: success came from "combining morphological segmentation with PLMs, ensembling, and ordinal-sensitive modeling". Traditional ML and n-gram features "did not yield competitive results"; GNNs, vision-language models, and LLMs (for prediction or augmentation) all underperformed PLM systems; extra allowed resources (SAMER corpus/lexicon) usually did not beat the strict track.

Leaderboard (sentence-level strict, QWK): !MSA 87.5, AMAR 86.4, mucAI 85.7, STBW 85.6, ZAI 85.5, Baseline III 84.6, Syntaxa 84.3, MorphoArabia 84.2, MARSAD 84.1, Noor 83.1, Qais 83.0, Phantoms 82.7, LIS 82.4, SATLab 82.3, PalNLP 81.1, GNNinjas 78.5, ANLPers 73.0, Pixel 68.4.

Document-level strict: !MSA 87.4, MorphoArabia 79.9, MARSAD 79.0, SATLab 77.6, mucAI 73.3, Baseline III 72.6. Note the organizers' stated limitation: document level was derived from sentence levels assuming the *hardest sentence* sets the level — that design pushes documents up and is exactly the assumption our tool inherits when we calibrate on BAREC documents.

### 2.2 What the top systems did, and what their ablations show

| Team (rank) | Method | Ablation / feature evidence | Link (status) |
|---|---|---|---|
| **!MSA** (1st, 87.5/87.4) | Confidence-weighted ensemble of AraBERTv2, AraELECTRA, MARBERT, CAMeLBERT; losses = CE, ordinal log loss, MSE regression, conditional ordinal regression; D3Tok; SAMER relabeled with their best model; ~10K synthetic rare-level samples via Gemini 2.5 Flash | **Post-processing that corrects prediction-distribution skew gave +6.3 QWK** — biggest single reported gain; model/loss diversity and augmentation named as the levers | [arXiv:2509.10040](https://arxiv.org/abs/2509.10040) (**loaded** abstract; full PDF at [arxiv.org/pdf/2509.10040](https://www.arxiv.org/pdf/2509.10040), not opened) |
| **AMAR** (2nd, 86.4) | Stacked meta-learner over 7 fine-tuned transformers; meta-features = per-model predictions, their average, average top probabilities | No feature ablation; supports ensemble + ordinal design | [aclanthology.org/2025.arabicnlp-sharedtasks.45](https://aclanthology.org/2025.arabicnlp-sharedtasks.45.pdf) (**loaded**) |
| **mucAI** (3rd, 85.7) | Conformal prediction sets + softmax-renormalized weighted average over the sets | **+1-3 QWK across base models** from uncertainty-aware decoding alone | [arXiv:2509.15485](https://arxiv.org/abs/2509.15485) (**loaded** abstract) |
| **Phantoms** (82.7) | AraBERTv02 [CLS] + 100 engineered features (out of 200+): word counts and lengths, POS/gender/number/aspect/case proportions from CAMeL disambiguation, morphological richness, verb:noun ratio, affix ratios, NER counts, sentiment, **dialect-ID MSA confidence**, stopword ratio, stem diversity. Selection: variance threshold → 0.95-correlation filter → Random Forest importance (top 100) | Shows a big hand-crafted feature set can roughly match the plain BERT baseline, but it landed 13 places below the winning ensembles. Their feature list is a useful catalogue for our per-dimension scores | [aclanthology.org/2025.arabicnlp-sharedtasks.49](https://aclanthology.org/2025.arabicnlp-sharedtasks.49.pdf) (**loaded**) |
| **Syntaxa** (84.3) | Dependency-graph GNN (see §1.6) | Syntax adds ~2.8 QWK over the same BERT | **loaded** |

Net read for our design: at BAREC, the residual signal our per-dimension features can add on top of a BERT-style model is small — the winners got there with segmentation, ensembling, ordinal losses and skew correction. The lesson for a *transparent* scorer is the ablation-friendly levers: D3Tok segmentation, ordinal-aware combination of dimensions, and correcting the fitted weights' skew toward middle levels.

### 2.3 Saddiki et al. 2018: the clearest sentence-length-vs-vocabulary-vs-morphology ablation

Source: "Feature Optimization for Predicting Readability of Arabic L1 and L2" ([aclanthology.org/W18-3703](https://aclanthology.org/W18-3703.pdf), **loaded**, full text).

Setup: 146 features over L1 (27,688 docs, ~6.9M tokens, 4 levels from grade 1-4 textbooks to adult novels; levels from a K-12 curriculum + adult fiction) and L2 (576 docs, 186K tokens, 4 ILR levels). MADAMIRA morphology, CamelParser syntax, SRILM per-level n-gram LMs (characters, tokens, lemmas, POS, morphemes, CATiB dependency tags). SVM best.

The L1 ablation (SVM accuracy, 4 classes) is the most useful table in the literature for us:

| Feature subset | L1 accuracy |
|---|---|
| Raw only, base statistics (incl. sentence length, word length, ARI/AARI/Al-Heeti formulas) | 79.3% |
| Raw + LM perplexity | 87.2% |
| Morphology, base + LM | 93.8-94.3% |
| Full raw+morph+syn, base+LM | **94.8%** |
| Syntax only, base | 78.0% |
| Syntax only, base+LM | 82.0-82.7% |

So: **raw features (where sentence length lives) are the weakest single class; per-level language-model perplexity adds 8 points on top of them; morphology is the strongest processing depth; syntactic features alone are not better than the raw baseline.** For L2 the full set reached 72.4% (45% error reduction), and adding L1-trained LM perplexities as features lifted L2 to 74.1% — perplexity from L1 material transfers to L2 difficulty.

Caveat for us: their L1 corpus is textbooks plus adult novels, so "level 4 = adult fiction" partly confounds difficulty with genre; and sentence length in their corpora comes from punctuated school text.

### 2.4 Nassiri, Cavalli-Sforza & Lakhouaja 2023 survey

"Approaches, Methods, and Resources for Assessing the Readability of Arabic Texts", ACM TALLIP ([doi 10.1145/3571510](https://dl.acm.org/doi/10.1145/3571510), **blocked**; full text read via [researcher.life mirror PDF](https://artefacts-discovery.researcher.life/full_text/DA-2/75/758bedea07d2355a9ee5782629c37e3f/full_text/d3c597b3edfb08d78b93783df8ed1b24.pdf), **loaded**).

Points that matter for us: diacritics "specify the intended word, its role in the sentence, and its pronunciation. Their absence may render words ambiguous and force readers to use significant prior syntactic and contextual knowledge"; schoolbooks for early grades are fully voweled, **L2 textbooks use selected diacritics**, and adult texts virtually none — i.e. tashkeel density tracks intended readership in published Arabic. Diglossia (home dialect vs school MSA) is named a structural difficulty for both L1 children and L2 learners. The survey's feature taxonomy matches Saddiki's; it recommends deeper morphosyntactic features and L2-specific resources.

### 2.5 SAMER: Liberato et al. 2024 and the SAMER resources

Source: "Strategies for Arabic Readability Modeling" ([aclanthology.org/2024.arabicnlp-1.5](https://aclanthology.org/2024.arabicnlp-1.5.pdf), **loaded**).

- Word- and fragment-level (not document) prediction on the SAMER corpus: 20,358 fragments, 3 levels (3/4/5, no easy levels 1-2 in the corpus), from 15 public-domain Arabic novels with two manually simplified parallel versions.
- Best system is a cascade: tuned MLE (word seen in training) → SAMER lexicon (40K lemmas, 5 levels) → CAMeLBERT. Word-level macro F1 87.5, fragment-level 87.9 on dev; blind-test 86.7/87.9.
- The frequency baseline they build on is relevant to our vocabulary dimension: frequency-sorted bins from a 12.6B-token corpus ([CAMeL Arabic Frequency Lists](https://github.com/CAMeL-Lab/Camel_Arabic_Frequency_Lists)) roughly reproduce SAMER levels, confirming the inverse frequency→readability link, but pure frequency loses badly to the lexicon and to BERT on the hard levels (Level 4/5 F1: frequency ~21-29 vs lexicon ~85-76).
- Rule from the SAMER guidelines worth keeping: a text's level = the **highest** level among its words. Their fragment label equals the max of word labels.

### 2.6 DARES

El-Haj, Almujaiwel, Premasiri, Ranasinghe, Mitkov, "DARES: Dataset for Arabic Readability Estimation of School Materials" ([aclanthology.org/2024.determit-1.10](https://aclanthology.org/2024.determit-1.10/), **loaded**).

- 13,335 instances from Saudi 2021 textbooks, two tasks: coarse (primary/middle/secondary) and fine (per grade). Labels come from the curriculum placement (not new human rating).
- CAMeLBERT-mix best of five Arabic transformers: coarse weighted F1 0.91 / macro 0.79; fine weighted F1 0.68 / macro 0.55.
- Data: [github.com/ArabicNLP-UK/DARES-Readability-Dataset](https://github.com/ArabicNLP-UK/DARES-Readability-Dataset) (listed; repo not opened).

### 2.7 Older formulas and studies (for completeness)

Al-Khalifa & Al-Ajlan 2010 ("Automatic readability measurements of the Arabic text", Arabian Journal for Science and Engineering 35(2C):103-124) added word bigram perplexity to counts and got 77.8% on 150 docs; El-Haj & Rayson 2016 (OSMAN), Al Tamimi et al. 2014 (AARI) and Cavalli-Sforza et al. 2014 are summarized in the table in the Saddiki paper (**all loaded** as Table 1 there). A newer ACM TALLIP paper, "Complex Concept-Based Readability Estimation from Arabic Curriculum" ([doi 10.1145/3770070](https://dl.acm.org/doi/10.1145/3770070), **blocked**) appeared repeatedly in searches; details **UNVERIFIED**.

**Sentence length vs vocabulary vs morphology, bottom line.** Across Saddiki 2018, SAMER and BAREC: raw sentence length is never the strongest signal once morphology-aware features are available, but it is never useless either. Morphological segmentation and lemma-level frequency/perplexity dominate. Our finding that BAREC leans on sentence length "by design" is consistent with these: length is what survives when a corpus has no morphological annotation.

---

## 3. Tashkeel and reading: numbers, and a usable ambiguity measure

### 3.1 The experimental record

| Study | Who read | What was measured | Result | Link (status) |
|---|---|---|---|---|
| Abu-Rabia 1999 (J. Psycholinguistic Research 28:93-101) | Native Arab 2nd and 6th graders | Comprehension of voweled vs unvoweled text | Vowelization improved comprehension for both grades | [link.springer.com/article/10.1023/A:1023291620997](https://link.springer.com/article/10.1023/A:1023291620997) (**blocked**; abstract via search snippet) |
| Abu-Rabia 2001 (Reading and Writing 14:9-22) | 65 skilled adult native speakers (Arabic L1, Hebrew L2) | Reading accuracy + comprehension, voweled vs unvoweled words and paragraphs | Even skilled adults read vowelized text better on accuracy and comprehension | [doi 10.1023/A:1008147606320](https://link.springer.com/article/10.1023/A:1008147606320) (**blocked**; abstract via search snippet) |
| Hermena, Drieghe, Hellmuth, Liversedge 2015 (JEP:HPP 41:494-507) | Skilled adult readers, eye tracking | Heterophonic-homograph verbs (active vs passive, e.g. *daraba/doriba*) in temporarily ambiguous sentences | Readers **benefited from diacritics when present only on the homograph**; full diacritization added visual-crowding costs; without diacritics readers followed default parsing strategies | [open PDF, White Rose](https://eprints.whiterose.ac.uk/id/eprint/99470/1/Hermena_et_al._2015_author_final.pdf) (**loaded**) |
| Hermena, Bouamama, Liversedge, Drieghe 2021 (PLOS ONE 16(11):e0259987) | Skilled readers, 3 eye-tracking experiments | Frequency, length, predictability effects with vs without disambiguating diacritics | Diacritics did **not** shrink frequency/length/predictability effects; diacritized targets cost **longer first-pass and later fixation times**, but diacritics **facilitated later sentence processing** | [journals.plos.org](https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0259987) (**loaded** after one retry) |
| Asadi 2017 (Writing Systems Research 9(2)) | (title study) | Reading with diacritics | "Vowelised but not necessarily easy to read" — vowelization does not uniformly help | [doi 10.1080/17586801.2017.1400493](https://www.tandfonline.com/doi/abs/10.1080/17586801.2017.1400493) (**blocked**; snippet only) |
| Asadi, Khateb, Shany 2017 (Journal of Research in Reading 40:S1) | 1st-6th graders, cross-sectional | Simple View of Reading + orthographic/morphological knowledge | Orthography + morphology add 10-22% variance beyond decoding × listening comprehension; decoding's contribution disappears once orthography/morphology are in the model | [open PDF via Zayed University](https://zai.zu.ac.ae/zairesources/651362/bcb4d0a3-94a2-4c2f-b4d1-f304da69b6bd.pdf) (**loaded**) |
| Midhwah & Alhawary 2020 (Modern Language Journal 104) | 54 English L2 learners of Arabic, 3 proficiency levels | Word-list and text reading: speed, accuracy, comprehension | Diacritics facilitate L2 word recognition and comprehension across proficiency levels (details behind Wiley's paywall) | [doi 10.1111/modl.12642](https://onlinelibrary.wiley.com/doi/10.1111/modl.12642) (**blocked**; abstract via [ERIC EJ1258186](https://eric.ed.gov/?id=EJ1258186) snippet, page itself failed to open) |
| Baazeem, Al-Khalifa, Al-Salman 2021 (Applied Sciences 11:8607) | 41 participants | Eye movements while reading Arabic texts of graded readability | Eye-tracking features improve readability prediction (first study linking Arabic readability to gaze) | [open PDF](https://pdfs.semanticscholar.org/4dfc/4d04cc6db98f054d76de96db6f1408f0a915.pdf) (**loaded**) |
| Baazeem et al. 2025, "AraEyebility" (Computation 13(5):108) | Arabic-speaking participants | First Arabic eye-tracking readability corpus, 57,617 words | Corpus release; text + gaze features for ML/DL readability models | [mdpi.com/2079-3197/13/5/108](https://www.mdpi.com/2079-3197/13/5/108) (**loaded**) |
| Al-Khalifa et al. 2025 (J. Eye Movement Research 18(4):30) | Readers of CA and MSA (AraEyebility corpus) | Fixations, regressions, revisits in CA vs MSA | **CA elicits ~30% more fixations and longer gaze than MSA; rare roots and diacritics lengthen gaze; readability levels modulate MSA eye metrics but flatten in CA** | [mdpi.com/1995-8692/18/4/30](https://www.mdpi.com/1995-8692/18/4/30) (**loaded**) |

The pattern for our scoring rule holds: for learners and children, missing diacritics cost accuracy and comprehension (Abu-Rabia 1999, 2001; Midhwah & Alhawary 2020). For skilled adults, full diacritization taxes first-pass reading while diacritics-on-ambiguities help (Hermena 2015, 2021). And diacritics *lengthen* gaze even in the 2025 corpus — "more tashkeel = easier" is wrong as a blanket rule; **"ambiguity left unresolved" is the right target**, which matches what BAREC's voweled sources (Quran, classical poetry) do to a naive correlation.

### 3.2 A computable "unresolved ambiguity" measure (two recent methods)

- **Esmail, Bar & Dershowitz 2022**, "How Much Does Lookahead Matter for Disambiguation? Partial Arabic Diacritization Case Study" (Computational Linguistics 48(4), open access, [aclanthology.org/2022.cl-4.20](https://aclanthology.org/2022.cl-4.20.pdf), **loaded**): diacritize each word twice — once seeing the whole sentence, once seeing only the text read so far. Keep diacritics exactly where the two predictions disagree. This operationalizes "ambiguity a reader must resolve by looking ahead". They built a new dataset of fully and partially vowelized text and show partial diacritization also improves MT quality vs no diacritics or random selection.
- **ElNokrashy & AlKhamissi 2024**, "A Context-Contrastive Inference Approach To Partial Diacritization" (ArabicNLP 2024, [arXiv:2401.08919](https://arxiv.org/abs/2401.08919), **loaded**; [PDF](https://aclanthology.org/2024.arabicnlp-1.8.pdf)): same idea as a drop-in for any diacritizer (CCPD), plus new quality indicators for partial diacritization, plus a behavioral experiment showing partially marked text is often easier to read than fully marked, sometimes easier than plain text.

For our tashkeel dimension, the two papers give a concrete recipe: for each token, compare a context-aware diacritization (or morphological disambiguation) with a context-free one; the **share of tokens whose reading changes when context is added** is an "unresolved ambiguity" score that (a) needs no human rating, (b) matches the psycholinguistic account, and (c) does not simply reward voweled classical texts with low difficulty. Counting analyses-per-token from CAMeL Tools' morphological analyzer (CALIMA Star, [camel-tools.readthedocs.io morphology API](https://camel-tools.readthedocs.io/en/latest/api/morphology.html), **loaded**) is the cheaper approximation: "share of tokens with >1 analysis" — but that is nearly all tokens in unvoweled text, so the context-contrast measure is the discriminating one.

No published readability study uses either measure yet — this would be novel, and defensible, for our tashkeel dimension.

### 3.3 Related but blocked

- Abu-Rabia & Taha and the 2021 listening-comprehension study (Journal of Educational Research, [doi 10.1080/00220671.2021.1872476](https://www.tandfonline.com/doi/full/10.1080/00220671.2021.1872476), **blocked**): diacritics in listening comprehension contexts; details UNVERIFIED.
- "Diglossia and Orthographic Complexity as Multiplicative but not Additive Challenges in Arabic: A Critical Review" (Journal of Psycholinguistic Research, [doi 10.1007/s10936-026-10214-3](https://link.springer.com/article/10.1007/s10936-026-10214-3), **blocked**, 2026): argues diglossia and orthography multiply rather than add; only the abstract snippet was readable.
- Saiegh-Haddad 2025, "Diglossic and Orthographic Features of Reading Comprehension in Standard Arabic: The Primacy of the Spoken Language" (Reading Research Quarterly, [doi 10.1002/rrq.598](https://ila.onlinelibrary.wiley.com/doi/abs/10.1002/rrq.598), **blocked**): cited because its bibliography confirmed the Asadi 2017 reference details.

---

## 4. Register

### 4.1 Detection tools

| Tool / corpus | What it does / contains | Key numbers | Link (status) |
|---|---|---|---|
| **CAMeL Tools dialect ID** (Salameh, Bouamor & Habash; MADAR Model-6 and Model-26) | Classifies 25 city dialects + MSA; outputs label plus per-dialect scores; can map to city/country/region | 26-way accuracy 67.9% at ~7-word sentences, >90% at 16+ words (9% relative error reduction over prior SOTA) | [API docs](https://camel-tools.readthedocs.io/en/latest/api/dialectid.html) (**loaded**); [Salameh et al. 2018, COLING](https://camel.abudhabi.nyu.edu/madar/static/pdfs/2018-COLING-Dialect.pdf) (**loaded**) |
| **MADAR corpus + lexicon** (Bouamor et al. 2018) | Parallel corpus of 25 city dialects + MSA in the travel domain; 1,045-concept 25-way lexicon | First fine-grained (city-level) dialect resource | [aclanthology.org/L18-1535](https://aclanthology.org/L18-1535.pdf) (**loaded**); data via [camel.abudhabi.nyu.edu/madar-parallel-corpus](https://camel.abudhabi.nyu.edu/madar-parallel-corpus/) and the [MADAR project page](https://sites.google.com/nyu.edu/madar/) |
| **NADI shared tasks** (2020-2024, Abdul-Mageed et al.) | Country/province-level dialect ID (2020-21); dialectal MT (2022); in 2024: multi-label dialect ID, **identification of the "level of dialectness"**, dialect→MSA MT | NADI 2024: 51 teams registered, 12 participated; winners 50.57 F1 (Subtask 1), 0.1403 RMSE (dialectness), 20.44 BLEU (MT) | [NADI 2024, arXiv:2407.04910](https://arxiv.org/abs/2407.04910) (**loaded**); 2021: [arXiv:2103.08466](https://arxiv.org/abs/2103.08466); code/data [github.com/ubc-nlp/nadi](https://github.com/ubc-nlp/nadi) |
| **CA vs MSA classifier** (Alkhazi & Teahan 2017, IJACSA 8(4)) | Character-based PPM compression classifier, Classical Arabic vs MSA, plus segmentation of mixed corpora | 95.5% accuracy (precision 0.958, F 0.954) on sampled text; also shows standard corpora mix CA and MSA, and that taggers degrade when applied across the two | [open PDF, thesai.org](https://thesai.org/Downloads/Volume8No4/Paper_56-Classifying_and_Segmenting_Classical_and_Modern_Standard_Arabic.pdf) (**loaded**) |
| **Historical-era classification** (Alhathloul & Ahmad 2026) | Neural classifiers over OpenITI and APCD corpora, binary to 15-era setups | Binary (classical vs modern) F1 0.83 (OpenITI) / 0.79 (APCD); 15-era F1 0.20 / 12-era 0.18 | [arXiv:2601.16138](https://arxiv.org/abs/2601.16138) (**loaded** abstract) |
| **Cross-register morphosyntax** (MDPI Information 17(10):934, 2026) | CoNLL-U benchmark combining Arabella (MSA) and MASAQ (CA); lexicon, CRF, Arabic-PLM fine-tuning, AraT5, LoRA on QARiB | Fine-grained XPOS does not transfer across registers; **CA→MSA transfer fails on modern named entities and punctuation** | [mdpi.com/2078-2489/17/10/934](https://www.mdpi.com/2078-2489/17/10/934) (**loaded**) |

For our register dimension, the practical stack is: CAMeL DID for MSA-vs-dialect with confidence scores (already what Phantoms used as a feature), the Alkhazi & Teahan PPM approach or a small trained classifier for classical-vs-modern (binary F1 ~0.8-0.83 is plenty for a share-of-text feature), and NADI 2024's "dialectness level" idea if we want a continuous dial instead of binary labels.

### 4.2 Register tied to difficulty

- The **JEMR 2025 eye-tracking study** (§3.1 table) is the strongest direct evidence: Classical Arabic text draws ~30% more fixations, longer gaze, more revisits than MSA; sentence-level features predict gaze in both; and readers' eye metrics track readability levels in MSA but flatten in CA. That last point matters for us: level-anchored calibration (BAREC's) may transfer poorly to classical books, because even human sensitivity to "level" compresses there.
- The MDPI 2026 study shows the failure is mechanical too: models trained on CA lack coverage of modern entities and punctuation, and fine-grained tags do not cross registers — a reason our morphology scores on classical books will be noisier.
- The Nassiri 2023 survey frames diglossia itself (home dialect vs MSA) as a structural difficulty for both native children and L2 learners; it reviews no numerical dialect-share→difficulty study.
- **I found no study that links dialect share or classical share of a text to a numeric difficulty score for learners.** BAREC contains dialect material (children's songs among its sources — Spacetoon appears in BAREC-TB's source list, **loaded**), but nobody has published a "dialect share predicts difficulty" result. Our zero weights for these dimensions reflect BAREC's composition, not evidence that register doesn't matter; the JEMR result points the other way for classical text.

---

## 5. Arabic language models for predictability

### 5.1 The models

| Model | Size / type | Training data (as stated) | Open? Licence | Link (status) |
|---|---|---|---|---|
| **AraGPT2** (Antoun et al. 2020) | 0.5B-1.46B params, GPT-2-style decoder | HF card lists: Wikipedia, Osian 1.5B-Arabic-Corpus, OSCAR Arabic, Assafir news (private); paper: "internet text and news articles"; perplexity 29.8 on held-out Wikipedia | Weights public on HF ([aubmindlab/aragpt2-base …](https://huggingface.co/aubmindlab/aragpt2-base)); exact licence not stated on the card — **UNVERIFIED** | [arXiv:2012.15520](https://arxiv.org/abs/2012.15520) (**loaded**); [HF card](https://huggingface.co/aubmindlab/aragpt2-base/raw/main/README.md) (**loaded**) |
| **AraBERT / AraELECTRA** (Antoun et al. 2020/21) | Encoders | Wikipedia + news; the workhorse of BAREC systems | Public on HF | cited in every loaded BAREC paper; [github.com/aub-mind/arabert](https://github.com/aub-mind/arabert) |
| **CAMeLBERT** (Inoue et al. 2021) | Encoder, MSA/CA/DA variants | Largest MSA pretraining set at the time (per Liberato et al. 2024); CA variant pretrained on classical text | Public via CAMeL Lab | cited in loaded papers; [camel-tools](https://github.com/CAMeL-Lab/camel_tools) |
| **Jais / Jais-chat** (Sengupta et al. 2023) | 13B decoder, Arabic-English | Arabic + English mixture incl. code; "Arabic-centric" foundation model | Open weights; HF cards carry the Apache-2.0 licence text (verified from card text in search results: "You may obtain a copy of the License at https://www.apache.org/licenses/LICENSE-2.0") | [arXiv:2308.16149](https://arxiv.org/abs/2308.16149) (**loaded**); [inception42/jais-13b](https://huggingface.co/inception42/jais-13b) |
| **AceGPT** (Yu et al., NAACL 2024) | Llama-2-based, culturally aligned | Further pretraining on Arabic texts, SFT with native Arabic instructions, RLAIF with a culture-aware reward model | Code/data/models released; weights on HF under the Llama-2 terms (**UNVERIFIED** exact licence text) | [arXiv:2309.12053](https://arxiv.org/abs/2309.12053) (**loaded**) |
| **ALLaM** (Bari et al. 2024) | 7B-13B+ decoder series (SDAIA) | Arabic-English mixture; parallel/translated data used for knowledge alignment | **Apache-2.0** per the HF card header read from the raw README snippet | [arXiv:2407.15390](https://arxiv.org/abs/2407.15390) (**loaded**); [humain-ai/ALLaM-7B-Instruct-preview](https://huggingface.co/humain-ai/ALLaM-7B-Instruct-preview) |
| **Fanar** (Qatar, QCRI/HBKU) | Fanar-2 family (27B etc.), Arabic-centric, classical + MSA | Used as an "Arabic-centric" open-weight LLM in the ARASEG and BAREC-TB benchmarks | Open-weight per its listing in ARASEG's model families | cited in loaded ARASEG/BAREC-TB papers |
| **Survey** (Malak et al. 2024) | Survey of Arabic LLMs | Covers encoder/decoder architectures and pretraining data "spanning Classical Arabic, Modern Standard Arabic, and Dialectal Arabic"; scores models on openness (code, data, weights, docs) | Finds dialectal data scarce and openness uneven | [arXiv:2410.20238](https://arxiv.org/abs/2410.20238) (**loaded** abstract) |

### 5.2 Evidence that surprisal/predictability predicts Arabic reading

- **AlJassmi, Warrington, McGowan, White, Paterson 2021** (Attention, Perception & Psychophysics; "Effects of word predictability on eye movements during Arabic reading", **loaded** via [open PDF, d-nb.info](https://d-nb.info/1248442679/34)): two experiments; predictable words get **shorter fixation times**; word-skipping is reduced in Arabic compared to Latinate scripts and less driven by predictability (orthographic/morphological load forces fixation). This is the basic licence to use predictability as an Arabic difficulty feature — it behaves like English surprisal for fixation duration, but the skipping channel is weaker.
- **Hermena et al. 2021** (PLOS ONE, **loaded**): Experiment 3 of the paper in §3.1 is literally "word predictability and diacritics-based disambiguation" — predictability effects replicate in Arabic.
- **Baazeem et al. 2021 and AraEyebility 2025** (§3.1): gaze features measurably improve Arabic readability prediction over text-only features. A 2025 follow-up ("Integrating Linguistic and Eye Movements Features...", Computation 13(11):258, [doi 10.3390/computation13110258](https://doi.org/10.3390/computation13110258)) was listed by MDPI's related-articles panel; I did not open it (**UNVERIFIED** details).
- **The only readability feature set that has actually used LM-based scores for Arabic** is Saddiki et al. 2018's per-level n-gram perplexities (§2.3), which were among their strongest features. **I found no published study that computes neural-LM surprisal per token for Arabic and validates it against perceived or graded difficulty.** For English, LM features were the strongest single family in Feng et al. 2010 (already in difficulty-dimensions.md); the Arabic gap is ours to fill or leave.

### 5.3 Which LM to use for books

- AraGPT2 is the natural surprisal source for MSA books: small enough to score every token of a novel, trained on news + web (Wikipedia, OSCAR, Osian). Its news-heavy training is a known bias: expect it to under-predict difficulty where texts resemble news and over-predict on classical or dialectal prose.
- For classical books, an Arabic-centric LLM with classical data in pretraining (Jais, Fanar; CAMeLBERT-CA for an encoder) is the better surprisal source. The MDPI 2026 cross-register study (§4.1) is direct evidence that MSA-trained models transfer badly to CA.
- Practical guardrail from the evidence above: whatever model we pick, compute surprisal on the **same segmentation** (D3Tok) used for the other dimensions — the BAREC result that segmentation is the highest-leverage preprocessing step applies to LM scores too.

---

## Resource table (datasets for the Arabic problem)

| Resource | Contents | Rated by | Voweled? | Variety | Licence / access |
|---|---|---|---|---|---|
| **BAREC** (Elmadani et al. 2025, ACL Findings) | 1,922 docs, 69,441 sentences, 1M+ words, 19 levels K→postgraduate | Native Arabic-speaking educators; IAA QWK 81.8% | Mixed sources across genres incl. religion (vowelization status per source not reported in what I read; treat as mostly undiacritized, and verify per source if it matters) | MSA + dialect children's songs (Spacetoon) + religious/classical material (source list per BAREC-TB) | Public: [barec.camel-lab.com](https://barec.camel-lab.com/); shared-task data on [HuggingFace](https://huggingface.co/datasets/CAMeL-Lab/BAREC-Shared-Task-2025-sent) and [GitHub](https://github.com/CAMeL-Lab/barec-shared-task-2025) |
| **ARASEG** (2026) | 1.45M tokens, 121,623 sentence boundaries, 8 genres, word-level boundary labels | Re-purposed gold treebank/BAREC segmentations; Quran/OT/NT verse boundaries | Mixed | MSA, CA (Quran), poetry | Code/data/models: [github.com/mbzuai-nlp/araseg](https://github.com/mbzuai-nlp/araseg); licence not stated in what I read |
| **BAREC-TB** (2026) | 156K words / 15,383 CATiB dependency trees of children's texts, 8 sources | 2 expert native annotators; IAA 96.3 UAS / 95.1 LAS | Mostly plain | MSA (children's, foundational) | "publicly available" per paper: [barec.camel-lab.com](https://barec.camel-lab.com/) |
| **CamelTB** (Habash et al. 2022) | 187K words, multi-genre CATiB trees, 56% Advanced / 44% Specialized | Professional treebanking | Mixed | **Classical Arabic + MSA** | via CAMeL Lab (cited in loaded papers; access route not opened by me) |
| **SAMER corpus** (Alhafni et al. 2024) | 4,289 docs / 20,358 fragments / 158K words, 3 levels, parallel simplifications of 15 public-domain novels | Human simplifiers (levels per SAMER lexicon scale) | Mostly plain | MSA (fiction) | [camel.abudhabi.nyu.edu/samer-simplification-corpus](https://camel.abudhabi.nyu.edu/samer-simplification-corpus/); [project page](https://sites.google.com/nyu.edu/samer) |
| **SAMER lexicon** (Al Khalil et al. 2020) | 40K lemma+POS pairs, 5 levels | 3 language professionals | Lemma list | MSA | public via SAMER project |
| **DARES** (El-Haj et al. 2024) | 13,335 instances from Saudi textbooks; coarse + per-grade labels | Curriculum placement (grades 1-12) | Mostly plain | MSA (education) | [github.com/ArabicNLP-UK/DARES-Readability-Dataset](https://github.com/ArabicNLP-UK/DARES-Readability-Dataset) |
| **MADAR** (Bouamor et al. 2018) | Parallel corpus, 25 city dialects + MSA, travel domain; 1,045-concept lexicon | Translators/annotators | Plain | Dialectal + MSA | [MADAR project](https://sites.google.com/nyu.edu/madar/); [parallel corpus page](https://camel.abudhabi.nyu.edu/madar-parallel-corpus/); mirror on archive.org |
| **NADI datasets** (2020-2024) | Tweets, multi-label country/province dialect labels; 2024 adds dialectness levels | Crowdsourced/expert dialect labels | Plain | Dialectal + MSA | [github.com/ubc-nlp/nadi](https://github.com/ubc-nlp/nadi) |
| **AraEyebility** (2025) | 57,617 words of Arabic text with eye-tracking data (CA + MSA) | Arabic-speaking readers' gaze | Mixed | CA + MSA | via the MDPI paper (data availability statement — check paper; I did not open the statement) |
| **EQTB** (2025) | Multi-layer Quranic treebank (hybrid annotation) | Expert annotators | Fully voweled | Classical (Quran) | Data in Brief 62 (2025) 111940 (**blocked**; access details UNVERIFIED) |

---

## Most useful for us

1. **ARASEG (2026)** — a ready-made benchmark and a fine-tuned CAMeLBERT that segments Arabic with no punctuation at 85.9 F1; directly replaces naive sentence splitting for classical books, and its punctuation-precision tables justify why our sentence-length numbers run too long.
2. **The BAREC 2025 shared-task findings** — the tested recipe for Arabic difficulty: D3Tok morphological segmentation + PLM ensembles + ordinal losses + skew-correcting post-processing (+6.3 QWK for !MSA); n-grams, GNNs and LLMs did not help. This is the strongest evidence base for how to weight and combine our dimensions.
3. **Saddiki et al. 2018 ablation** — the cleanest sentence-length vs vocabulary vs morphology vs syntax comparison for Arabic: raw features (incl. sentence length) 79.3%, +LM perplexity 87.2%, morphology 93.8%, full 94.8%; syntax alone 78%. Tells us where the marginal value of each of our dimensions lies.
4. **The two partial-diacritization papers (Esmail et al. 2022; ElNokrashy & AlKhamissi 2024)** — give us a computable, defensible "unresolved ambiguity" measure for tashkeel (context-contrast: mark/read only words whose reading changes with right-context), instead of a tashkeel density that penalizes the Quran and rewards modern print.
5. **Al-Khalifa et al. 2025 (JEMR) eye-tracking of CA vs MSA** — the only quantitative evidence tying classical register to reading effort (CA ≈ +30% fixations; readability sensitivity flattens in CA), plus the CA-vs-MSA classifier (95.5%, Alkhazi & Teahan 2017) and CAMeL DID / NADI dialectness levels as the tools to compute a classical and dialect share per book.

**Still missing from the literature (checked, not found):** a study tying dialect or classical share to a numeric learner-difficulty score; neural-LM surprisal validated against Arabic difficulty ratings; any Arabic book-level (not sentence/passage) readability evaluation; and a published measure of wa-coordination chain length as difficulty.
