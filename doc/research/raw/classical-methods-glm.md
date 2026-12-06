# Research: difficulty and readability of Classical Arabic and Islamic texts

Raw research report for the classical/Islamic benchmark. Worker: GLM (Mistral Vibe), task `task_120ca0fed828`.
Builds on [../../calibration.md](../../calibration.md), [../difficulty-dimensions.md](../difficulty-dimensions.md), [arabic-data-agy.md](arabic-data-agy.md) (datasets: BAREC, SAMER, GLOSS, DARES, AraEyebility, ReadMe++, Hindawi) and [arabic-methods-glm.md](arabic-methods-glm.md) (JEMR eye-tracking, CA-vs-MSA classifiers, Arabic LMs, tashkeel evidence). I do not repeat those, except one-paragraph summaries where needed.

**Link status convention.** **loaded** = I opened the page this session. **blocked** = publisher refused scripts; the abstract came from the search index and I could not open the page. **UNVERIFIED** = I could not confirm beyond a snippet, or the claim comes from a page I could not open.

---

## The short answer

1. **No readability study exists for the Islamic-sciences bookshelf.** There is no labelled corpus of fiqh, nahw, usul, or mustalah al-hadith texts, no classical equivalent of BAREC, and no study that scores a matn against its sharh. The closest direct evidence is one 2025 eye-tracking study (Classical vs Modern Standard Arabic on AraEyebility paragraphs) and genre-level morphology benchmarks.
2. **What makes classical text hard is measured, at least partly:** archaic/rare vocabulary and rare roots (gaze lengthens), heavier morphology and clitic stacking (stem accuracy of MSA analyzers drops to ~0.55–0.60 on hadith/fiqh prose), full tashkeel (lengthens gaze for skilled readers), and compressed sentence style. Word and sentence length predict gaze in both registers, but **readers' sensitivity to readability levels flattens in Classical Arabic** — a warning for using level-anchored calibration on classical books.
3. **Ready-made classical resources exist for the scorer:** CAMeLBERT-CA (pretrained on 847M words of classical Arabic), the CAMeL Classical Arabic frequency list (CC BY-SA 4.0, 2.4M word types), KSUCCA (50M words of 7th–11th-century text, genre-labelled, free), Tashkeela (75.6M fully voweled words, GPLv2), the Quranic Arabic Corpus (treebank + lemma frequencies), and the whole Shamela library as category-labelled full text (8,538 books, 40 categories) on Hugging Face.
4. **Genre classification of classical books works** (SVM on most-frequent words at ~90%+ on KSUCCA genres; classical-vs-modern binary era classification at F1 0.83). Madhhab and per-science labels are not a classifier output, but **Shamela's own 40 subject categories** (and usul.ai's genre browse) supply the labels for free.
5. **The ladder evidence separates *knowledge assumed* from *linguistic difficulty*, and mostly says they move together at the matn level but invert at the sharh level.** Concision is the design goal of a matn/mukhtasar ("utmost brevity... to facilitate study and memorization"), and versified matn (nazm) compresses "two rules in one verse", which makes the later-rung text *harder to read alone* — the sharh, placed *later* on the knowledge ladder, is linguistically *easier* (longer, explained, fewer ellipses) than its matn. A benchmark built from these pairs must therefore expect the sharh to score LOWER on our reading-difficulty measures while remaining the more "advanced" book, and that inversion is itself a testable prediction.

---

## 1. Readability and complexity of Classical Arabic and Islamic-science texts

### 1.1 The one direct measurement: eye-tracking Classical vs MSA

**Eye Movement Patterns as Indicators of Text Complexity in Arabic: A Comparative Analysis of Classical and Modern Standard Arabic** (*Journal of Eye Movement Research* 18(4):30, 2025; authors at King Saud University — author names not captured in what I read) — [doi.org/10.3390/jemr18040030](https://doi.org/10.3390/jemr18040030) (**loaded**). Uses the AraEyebility corpus (587 paragraphs, 92 books; 442 MSA, 145 Classical; already in our benchmark as `araeye`).

Findings that matter to us:

- **CA text draws ~30% more fixations, longer fixation durations, and more revisits than MSA** on matched corpus paragraphs.
- **Word length drives fixation durations, and the effect is amplified in CA** — the authors attribute this to templatic morphology and inflected endings raising the processing cost of long words.
- **Rare roots and diacritics lengthen gaze** — direct evidence for "rare morphology" and "tashkeel load" as difficulty features. (Consistent with the tashkeel finding in [arabic-methods-glm.md](arabic-methods-glm.md) §3: for skilled adults, full diacritics *cost* first-pass time.)
- **Readability levels modulate MSA eye metrics but flatten in CA.** Readers of classical text treat it as intrinsically hard and stop differentiating between nominal easy/medium/difficult bands. This is the most important single finding for calibration: **BAREC-style level anchoring may simply not transfer to classical books**, and our own `araeye` benchmark inversion (our score runs backwards on AraEyebility labels) is consistent with it — the study that AraEyebility itself supports says human gaze barely tracks those labels in CA either.
- Sentence-level features were the significant predictors of gaze **across both registers** — sentence length/complexity survives as a difficulty signal even in classical prose.

### 1.2 Where classical text already sits in our labelled data

From the local BAREC v1.0 audit in [arabic-data-agy.md](arabic-data-agy.md) §4.5 (figures verified there): Quran 42 docs, mean level 13.2 of 19, 83.4% diacritized; Hadith 75 docs, mean 10.6, 78.6% diacritized; Hanging Odes (pre-Islamic poetry) mean 16.3; al-Kashkuul (classical anthology) 11.1. So BAREC's own educators place the Quran and pre-Islamic poetry near the top of a kindergarten-to-postgraduate scale, but hadith material mid-scale — which fits the flattening problem: the educators' levels for voweled religious texts follow convention ("this is scripture, so it is hard") more than measurable sentence-level complexity. BAREC-X (1,793 sentences, 3 educators, reasons in 6 categories including a separate **`content`** category) is the only place where "knowledge assumed" is explicitly separated from vocabulary/syntax in an Arabic readability dataset ([BAREC-X paper](https://aclanthology.org/2026.aacl-long.156/), loaded in the earlier report).

### 1.3 Why MSA-trained tools fail on classical and Islamic text: the morphology evidence

**Domain Sensitivity in Arabic Morphological Analysis** (Minaei-Bidgoli, AlShuhayeb & Hossayni, *Journal of Open Humanities Data* 12:18, 2026) — [doi.org/10.5334/johd.418](https://doi.org/10.5334/johd.418) (journal site **blocked** to scripts; full PDF **loaded** from the publisher's mirror [reference-global.com](https://reference-global.com/download/article/10.5334/johd.418.pdf)). Benchmarks Farasa, CAMeL, and ALP on NAFIS (MSA), the Quranic corpus, and Noor-Ghateh (hadith/fiqh):

| Measure | MSA (NAFIS) | Quranic | Hadith/fiqh (Noor-Ghateh) |
|---|---|---|---|
| Token-level exact match, CAMeL | 0.68 | 0.80 | 0.81 |
| Morpheme-level accuracy, CAMeL | 0.793 | 0.826 | **0.634** |
| Stem accuracy, CAMeL | 0.730 | 0.970 | **0.601** |
| Stem accuracy, Farasa | 0.189 | 0.879 | 0.552 |

Reading of the numbers:

- Classical text is morphologically *regular*, so token-level segmentation often scores **better** than on MSA. The failure is lexical: **archaic and templatic forms (Form VIII/X verbs, hollow verbs, quadriliterals) and dense clitic stacks are absent from MSA-trained lexicons**, and stem/suffix accuracy collapses on hadith/fiqh prose (~0.55–0.60).
- The paper's own summary: analyzers show "systematic weaknesses when confronted with classical lexical forms, dense clitic constructions, and archaic morphological patterns, especially at the stem and suffix levels."
- Companion dataset: **Noor-Ghateh** ([doi.org/10.5334/johd.409](https://openhumanitiesdata.metajnl.com/articles/10.5334/johd.409) **blocked**; [arXiv:2307.09630](https://arxiv.org/abs/2307.09630) **UNVERIFIED**, not opened) — manually curated fine-grained morphological annotations of classical hadith/fiqh text, published as a benchmark.

Practical consequence for our scorer: **CAMeL Tools handles Quran decently and classical prose badly** (Camel Morph itself is MSA + Egyptian only; [Camel Morph MSA paper](https://aclanthology.org/2024.lrec-main.240.pdf), loaded in the earlier report). Morphology and ambiguity measures computed with MSA analyzers on fiqh/usul books will be noisy, in a *downward* direction (real classical morphology looks "simpler" to the analyzer than it is).

### 1.4 What features matter: summary across the sources

| Feature | Evidence | Source |
|---|---|---|
| Archaic / rare vocabulary, rare roots | Lengthens gaze; drives era classification (vocabulary obsolescence separates classical from modern, binary F1 0.83 on OpenITI); missing from MSA analyzer lexicons | JEMR 2025 (**loaded**); [era paper](https://arxiv.org/abs/2601.16138) (**loaded**); johd.418 (**loaded**) |
| Morphological load, clitic density | Stem accuracy of analyzers drops with clitic count; Form VIII/X, hollow verbs, quadriliterals are the error classes | johd.418 (**loaded**) |
| Word length | Drives fixations, amplified in CA | JEMR 2025 (**loaded**) |
| Sentence-level features | Significant predictors of gaze in both CA and MSA | JEMR 2025 (**loaded**) |
| Tashkeel | Full diacritics lengthen gaze for skilled readers; rare in most classical editions except Quran/hadith/matns | JEMR 2025 (**loaded**); [arabic-methods-glm.md](arabic-methods-glm.md) §3 |
| Terminology density (mustalahat) | No direct study; the sharh genre exists to unpack it (see §4); morphology paper shows domain lexicons miss fiqh terms | §4 below |
| Ellipsis / concision (ijaz) | Core design property of matn/mukhtasar per genre scholarship; no psycholinguistic measurement found | Opwis (**loaded**), see §4 |
| Versified matn (nazm) | Rajaz meter chosen for memorization, not comprehension; "two rules in one verse", "difficult without commentary" | Studio Arabiya (**loaded**), §4 |
| Cross-references (isnad, Quran/quotation) | Recognized as an open computational problem for hadith ("cross-source links with Qur'an and seerah" named a key gap); isnad datasets exist (Sanadset 650K) | [hadith LLM review](https://arxiv.org/abs/2608.20364) (**loaded** abstract); Sanadset ([PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC9440281/) **UNVERIFIED**, not opened) |
| Rhymed prose (saj') | No readability study found; only literary-historical treatments (e.g. [Wikipedia: Saj'](https://en.wikipedia.org/wiki/Saj%27), not a difficulty source) | gap |

Surveys that confirm the field has no difficulty labelling for these texts: **Arabic NLP for Qur'anic research: a systematic review** ([Springer AI Review 2022](https://link.springer.com/article/10.1007/s10462-022-10313-2) **blocked**), **Computational and NLP studies of hadith literature: a survey** ([Springer AI Review 2019](https://link.springer.com/article/10.1007/s10462-019-09692-w) **blocked**), **Hadith computational science in the age of LLMs** ([arXiv:2608.20364](https://arxiv.org/abs/2608.20364) **loaded** abstract: "progress remains constrained by narrow corpora... commentary and explanatory literature, cross-source links" remain open gaps), and a Frontiers 2025 Qur'anic-NLP survey describing Quran and hadith as "complex texts embedded with polysemy, sarcasm, hyperbole, and other linguistic features" ([frontiersin.org](https://www.frontiersin.org/journals/signal-processing/articles/10.3389/frsip.2025.1535166/xml) **UNVERIFIED**, not opened).

---

## 2. Classical Arabic resources a difficulty scorer could use

### 2.1 Quick table

| Resource | What it is | Size | Licence | Voweled? | Access (status) |
|---|---|---|---|---|---|
| **CAMeLBERT-CA** | BERT encoder pretrained on Classical Arabic (CAMeLBERT family; evaluated on NER/POS/sentiment/DID/poetry tasks) | 847M words CA pretraining | **UNVERIFIED** (model card does not state a licence in the sections I read) | mixed source text | [HF: CAMeL-Lab/bert-base-arabic-camelbert-ca](https://huggingface.co/CAMeL-Lab/bert-base-arabic-camelbert-ca) (**loaded**); paper: "The Interplay of Variant, Size, and Task Type in Arabic Pre-trained Language Models", Inoue et al., WANLP 2021 (citation as printed on the loaded model card and the frequency-list LICENSE) |
| **CAMeL Arabic Frequency Lists (CA)** | Word-type frequency list from CAMeLBERT-CA pretraining data | 2.4M unique types / 847M tokens | **CC BY-SA 4.0** (LICENSE.txt **loaded**) | raw types, mixed | [GitHub: CAMeL-Lab/Camel_Arabic_Frequency_Lists](https://github.com/CAMeL-Lab/Camel_Arabic_Frequency_Lists) (**loaded**) |
| **KSUCCA** | King Saud University Corpus of Classical Arabic; pre-Islamic to 4th Hijri c. (7th–early 11th c. CE); genre-balanced (Religion 46.7%, Linguistics 14.0%, Literature 14.3%, Science 12.7%, Sociology 5.4%, Biography 6.9%); raw, unvoweled (only Quran voweled) | 50M tokens, 410 texts | free download; no licence stated on the SourceForge page (**UNVERIFIED**) | mostly unvoweled | [SourceForge](https://sourceforge.net/projects/ksucca-corpus/) (**loaded**); design paper: [Alrabiah et al., WACL-2 2013](https://eprints.whiterose.ac.uk/81860/1/TheDesignConstruction50MillionWordKSUCCA.pdf) (**loaded**) |
| **Tashkeela** | Fully vocalized texts, classical + modern | 75.6M words (SourceForge); "97 books" per the paper abstract snippets (**UNVERIFIED**) | **GPLv2** (SourceForge page **loaded**) | **fully voweled** | [SourceForge](https://sourceforge.net/projects/tashkeela/) (**loaded**); paper: Zerrouki & Balla, *Data in Brief* 2017 ([doi](https://dx.doi.org/10.1016/j.dib.2017.01.011), cited on the SourceForge page) |
| **Quranic Arabic Corpus** | Word-by-word grammar/morphology/dependency treebank of the Quran + lemma frequency lists | the whole Quran | free download for research; exact terms **UNVERIFIED** (download page loads but is JS-rendered) | **fully voweled** | [corpus.quran.com/download/](https://corpus.quran.com/download/) (**loaded**) |
| **OpenITI corpus** | Machine-readable premodern Islamicate texts in mARkdown (OpenITI URI per text = `HHHHAH.Author.Title.Version`), with author/date metadata; public domain texts | thousands of Arabic (and Persian/Turkish) texts | open access; texts premodern (public domain); corpus-level licence terms on the release repo | unvoweled | [openiti.org/documentation/](http://openiti.org/documentation/) (**loaded**); releases: [GitHub OpenITI/RELEASE](https://github.com/OpenITI/RELEASE) and [Zenodo](https://zenodo.org/records/10007820) (not opened this session) |
| **Shamela dumps (HF)** | Full text of the Shamela library by **category (40), book, volume, page**, with `book_id` = shamela.ws id, footnotes separate | 8,538 books / 7.55M pages / 15.8 GB | gated HF dataset; **no licence stated on the card**; underlying classical texts are public domain (card's own description) | varies by edition (mostly unvoweled with partial vocalization) | [HF: mhaamh19/shamela_books_text_full](https://huggingface.co/datasets/mhaamh19/shamela_books_text_full) (**loaded**, gated); sibling dump [AuthenticIlm/Shamela4_Full_DB](https://huggingface.co/datasets/AuthenticIlm/Shamela4_Full_DB) (**UNVERIFIED**, not opened) |
| **usul.ai** | Search/analysis site over 15,000+ texts "including all of Shamela", browsable by genre (e.g. Fiqh 5,852 texts, Hadith sciences 2,964, Arabic language 1,482, Quranic sciences 915) | 15,000+ texts | site terms **UNVERIFIED** | varies | [usul.ai](https://usul.ai/) (**loaded**) |
| **Noor-Ghateh** | Manually curated morphological annotations of classical hadith/fiqh text (benchmark for analyzers) | not stated in what I read | open data paper | — | [johd.409](https://openhumanitiesdata.metajnl.com/articles/10.5334/johd.409) **blocked**; [arXiv:2307.09630](https://arxiv.org/abs/2307.09630) **UNVERIFIED** |
| **Sanadset 650K** | Hadith narrator-chain data extracted from hadith books (isnad structure) | 650K | **UNVERIFIED** | — | [ScienceDirect](https://www.sciencedirect.com/science/article/pii/S2352340922007478) **UNVERIFIED** (not opened) |

### 2.2 Classical-trained language models

- **CAMeLBERT-CA** is the only open encoder pretrained specifically on classical Arabic (847M words). The CAMeLBERT paper's headline result (from the model card and paper, **loaded**) is that *variant matters*: fine-tuning on the matching variant beats bigger mismatched models on several tasks. For us: a CAMeLBERT-CA surprisal or a CA-frequency vocabulary coverage measure would behave far better on fiqh/nahw books than news-trained AraGPT2/wordfreq (the [arabic-methods-glm.md](arabic-methods-glm.md) §5 recommendation, same conclusion).
- **Jais** (Cerebras/Inception/G42; [arXiv:2308.16149](https://arxiv.org/html/2308.16149) **loaded**): Arabic training data includes, besides web/news, a combined "other sources" set that contains poetry and **hadith data (the `hadith-islamware` GitHub dump)**. So classical/religious text is a small explicit component. Jais 3 ([arXiv:2611.10224](https://arxiv.org/abs/2611.10224), **UNVERIFIED**, snippet only) notes most natural Arabic web text "is classical, religious, or news prose".
- **Fanar** (QCRI, Qatar; [arXiv:2501.13944](https://arxiv.org/pdf/2501.13944) **loaded**): pretraining includes "news articles and books spanning literature, religion, politics, culture and history" and "classical and contemporary Arabic poetry". Fanar 2.0 ([arXiv:2603.16397](https://arxiv.org/pdf/2603.16397) **loaded**) adds **Fanar-Diwan** (classical Arabic poetry generation with metre and diacritization control, fine-tuned on classical poetic corpora) and **Fanar-Sadiq** (Islamic knowledge retrieval over fiqh/Quran/prayer domains). Note the same paper says an Islamic-content RAG covers "Quran and Hadith tracks using Sunni canonical sources and the jurisprudence track covers the four Sunni schools" ([arfadia.com summary](https://www.arfadia.com/blog/fanar-qatar-sovereign-arabic-ai/) **UNVERIFIED**, not opened).
- **No "classical GPT" exists as a distinct open resource.** What exists is CAMeLBERT-CA (encoder), classical poetry generators (Fanar-Diwan; also the poetry-generation line surveyed in [arXiv:2307.06218](https://arxiv.org/html/2307.06218) **UNVERIFIED**, snippet only), and classical components inside Jais/Fanar pretraining. The practical choice for a surprisal measure on classical books is CAMeLBERT-CA (cheap, variant-matched) or Jais/Fanar (generative, Arabic-centric).

### 2.3 Frequency lists built on classical corpora

- **CAMeL CA frequency list** (CC BY-SA 4.0): 2.4M word types from 847M tokens of the CAMeLBERT-CA pretraining data. This is the drop-in classical counterpart of `wordfreq`: compute coverage/n95 against *classical* frequencies so that matn vocabulary stops being misjudged by news counts. Loaded and downloadable as TSV from GitHub.
- **KSUCCA**: 50M tokens of genuine 7th–11th-century text across Religion / Linguistics / Literature / Science / Sociology / Biography, with subgenres (Quran, Hadith, Tafsir, Quranic studies, Hadith studies, Belief, Jurisprudence, Principles of jurisprudence / Grammar and morphology, Language, Lexicons...). A classical lemma/word list or a per-science frequency profile can be rebuilt from it. SourceForge download **loaded**; site also at ksucorpus.ksu.edu.sa (not opened).
- **Quranic Arabic Corpus lemma frequency** ([corpus.quran.com/lemmas.jsp](https://corpus.quran.com/lemmas.jsp) **loaded** in search; page is JS-rendered): lemma-by-frequency lists of the Quran, download from the data page. Useful as a small "Quranic vocabulary" reference (classical learner sites already use "the 500 most common Quranic words" style claims — e.g. [kalimah-center.com](https://kalimah-center.com/learn-arabic-to-understand-quran/) **UNVERIFIED**).
- **Tashkeela** (GPLv2): 75.6M fully voweled words from 97 classical + modern books — the largest voweled classical-ish corpus, usable both for a voweled-classical frequency list and for testing our tashkeel measures on real (not auto-generated) vocalization.

### 2.4 Morphology and lemmatization on classical text

See §1.3 for the numbers. Summary answer to the task's question "how well does CAMeL Tools handle classical text":

- **Quran:** well at the token level (0.80 exact match; morpheme-level 0.826 for CAMeL), because the Quran is morphologically regular — and the Quranic Arabic Corpus provides gold annotations anyway.
- **Hadith and fiqh prose:** poorly at the stem level (0.60 CAMeL, 0.55 Farasa). Archaic lexical forms and clitic density are the failure modes; the current Camel Morph models are MSA + Egyptian only.
- So: **use CAMeL Tools on classical books only for tokenization and coarse analysis; treat its morphological output (lemmas, analyses-per-token) on fiqh/usul text as unreliable**, or lean on CAMeLBERT-CA-based disambiguation instead.

### 2.5 Technical-term lexicons per science (mustalahat)

**Finding: no machine-readable mustalahat lexicon exists for any Islamic science.** What exists:

| Resource | Science | Form | Status |
|---|---|---|---|
| *Mawsu'at Mustalahat Usul al-Fiqh* (encyclopedia of usul terms) | Usul al-fiqh | scanned book on Archive.org | [archive.org](https://archive.org/details/MausuahMustalahatUsululFiqh1) **UNVERIFIED** (not opened) |
| *Al-Mustalahat al-Usuliyyah: nash'atuha wa tasalsuluha al-tarikhI* | Usul al-fiqh | printed book | [sifatusafwa.com](https://www.sifatusafwa.com/en/usool-al-fiqh/al-mustalahat-al-usuliyyah-nasha-tuha-wa-tasalsuluha-at-tarikhi.html) **UNVERIFIED** (not opened) |
| Mustalahat al-hadith term list | Hadith science | web glossary | [damas.nur.nu](https://damas.nur.nu/685/mustalahat-terminology-brief/) **UNVERIFIED** (not opened) |
| Fiqh terminology glossary | Fiqh | web glossary (English) | [islamic-laws.com](https://www.islamic-laws.com/fiqh_terminology.htm) **UNVERIFIED** (not opened) |
| Mustalahat al-fiqhiyya article | Fiqh | blog post | [talibulilmweb.wordpress.com](https://talibulilmweb.wordpress.com/2017/01/02/mustalahat-al-fiqhiyya-technical-terms-used-in-fiqh/) **UNVERIFIED** (not opened) |

Practical path: **build the term lists ourselves** from the Shamela dump (40 categories) or KSUCCA subgenres — e.g. extract terms that are frequent in a science's corpus but rare in the others (simple domain-contrast keyword extraction). That gives a computable "terminology density" measure per science without any hand-built lexicon, and it is exactly the feature the sharh genre is built to reduce.

---

## 3. Genre and subject classification for classical Arabic books

| System / study | Labels | Data | Performance | Source (status) |
|---|---|---|---|---|
| **Genre identification of classical Arabic text** (Al-Yahya et al., CMC 60(2), 2019) | KSUCCA genres (Religion, Linguistics, Literature, Science, Sociology, Biography) | KSUCCA texts, most-frequent-word stylometric features | SVM best of five methods (SVM / Delta / KNN / NB / NSC); MFW size is the key hyperparameter | [PDF](https://cdn.techscience.cn/files/cmc/2019/v60n2/20190725072144_85363.pdf) (**loaded**) |
| **Automatic classification into historical eras** (Alhathloul & Ahmad 2026) | classical vs modern (binary) up to 15 eras; vocabulary obsolescence as signal | OpenITI + APCD corpora (pre-Islamic to modern) | binary F1 0.83 (OpenITI) / 0.79 (APCD); ~0.20 at 12–15 eras | [arXiv:2601.16138](https://arxiv.org/abs/2601.16138) (**loaded**) |
| **Shamela subject categories** | 40 categories (e.g. Fiqh, Tafsir) supplied by the library itself, joined per `book_id` | 8,538 books with category labels | labels, not a classifier — but a free training set for a by-science classifier | [HF dataset card](https://huggingface.co/datasets/mhaamh19/shamela_books_text_full) (**loaded**) |
| **usul.ai genres** | browse by science (fiqh 5,852 texts, hadith sciences 2,964, Arabic language 1,482, Quranic sciences 915, doctrines 2,075...) | 15,000+ texts incl. all of Shamela | labels + search | [usul.ai](https://usul.ai/) (**loaded**) |
| **KSUCCA genre scheme** | 7 genres / subgenres incl. Hadith, Exegesis, Jurisprudence, Principles of Jurisprudence, Grammar and Morphology | the corpus itself is genre-labelled at text level | — | [design paper](https://eprints.whiterose.ac.uk/81860/1/TheDesignConstruction50MillionWordKSUCCA.pdf) (**loaded**) |
| **CA vs MSA / era / dialect share** | register features for our own scorer | Alkhazi & Teahan PPM classifier (95.5% CA-vs-MSA), era classifier | covered in [arabic-methods-glm.md](arabic-methods-glm.md) §4 | see that report |

**Madhhab and period classifiers: none found.** No published classifier assigns a classical book to a madhhab or a period with released data. Both labels are derivable in practice: Shamela's category system subdivides fiqh by school (per the library's own browsing structure — **UNVERIFIED** in detail, I did not open shamela.ws), OpenITI metadata carries author death dates (the era paper used exactly this), and usul.ai's fiqh collection is school-tagged in the library tradition. For the benchmark we need at most *manual* assignment of a handful of books, so the absence of a classifier is not a blocker.

---

## 4. The ladder: matn / sharh / hashiya / mukhtasar as difficulty evidence

### 4.1 What the genre scholarship says

- **Opwis, "The Discursive Tradition of Commentaries (shuruh) — Lessons from Matn Abi Shujaʿ"** (Islamic Law Blog, 2022) — [islamiclaw.blog](https://islamiclaw.blog/2022/09/08/the-discursive-tradition-of-commentaries-shuruh%CC%A3-lessons-from-matn-abi-shuja%CA%BF/) (**loaded**). On *Matn Abi Shujaʿ* (متن أبي شجعة, *al-Taqrib* / *Ghayat al-ikhtisar*, a Shafi'i mukhtasar of fiqh): the author "aims, in his own words, at **utmost brevity and succinctness in order to facilitate the study and memorization** of law"; he "mostly states the rule on a legal instance, rarely hinting at disagreement". Commentaries and glosses then "explain the unknown words and ambiguous sentences", "not only explain the rules but elaborate on them, expand into unaddressed topics, and provide a springboard for debates and ideas not found in the Matn". This is the cleanest scholarly statement of the mechanism: **the matn compresses for memory; the sharh decompresses for understanding.**
- **Studio Arabiya, "Alfiyyat Ibn Malik vs. Al-Ajurrumiyyah"** — [studioarabiya.com](https://studioarabiya.com/alfiyyat-ibn-malik-vs-al-ajurrumiyyah/) (**loaded**), and **"How to Progress From Al-Ajrumiyyah to Alfiyyat Ibn Malik"** — [studioarabiya.com](https://studioarabiya.com/how-to-progress-from-al-ajrumiyyah-to-alfiyyat-ibn-malik/) (**loaded**). Practitioner description of the nahw ladder (الآجرومية *al-Ajurrumiyya* → قطر الندى *Qatr al-Nada* → ألفية ابن مالك *Alfiyyat Ibn Malik*). Their comparison table (paraphrased):

| | Al-Ajurrumiyyah (matn) | Alfiyyat Ibn Malik (matn, nazm) |
|---|---|---|
| Form | short prose, clear compact sentences | ~1,000 verses of rajaz poetry |
| Detail | essential rules | conditions, exceptions, rare cases |
| Terms | basic grammar vocabulary | many new technical terms |
| Reading | clear classical prose | compressed verse, "two rules in one verse" |
| Commentary | strongly recommended | "you can't do without one" |

  The key sentences: "The meter makes memorizing it very easy. But it also makes understanding the verses difficult without commentary"; a student who jumped from the primer to the Alfiyyah was humbled in three pages — "the verses were dense... terms he had never met appeared in every line". The roadmap inserts a morphology bridge and **Qatr al-Nada** as the traditional intermediate text, then the Alfiyyah **with a commentary (Ibn Aqil's is most widely taught)**.
- **"Four Kinds of Classical Texts"** (Maliki Fiqh QA, Sheikh Harun Saleh) — [malikifiqhqa.com](https://malikifiqhqa.com/articles/how-are-islamic-texts-classified-sh-harun-saleh/) (**blocked**; from the search snippet: matn / mukhtasar / sharh / hashiya, with a hashiya commenting on the sharh and a sharh sometimes not covering every part of the matn — **UNVERIFIED** beyond this).
- **The mukhtasar genre** (Brill, *Arabica* 72(4-5), 2025, "The Muḫtaṣar and Its Role in the Islamic Legal Schools" — [brill.com](https://brill.com/view/journals/arab/72/4-5/article-p397_1.xml) **blocked**, **UNVERIFIED**; and [Wikipedia: Mukhtasar](https://en.wikipedia.org/wiki/Mukhtasar) not opened): genre scholarship treats the mukhtasar as a *concise handbook characterized by concision relative to other legal genres*, i.e. an abridgement written for manageability, not for standalone readability.
- **Hawza/madrasa curricula** as ladder witnesses: the Najaf hawza curriculum article ([ijtihadnet.com](http://ijtihadnet.com/article-najaf-%E1%B8%A5awzah-curriculum/) **blocked**, **UNVERIFIED**: snippet says the curriculum begins with Arabic grammar and the Alfiyya is memorized as the primary text). Institute ladders are public everywhere (e.g. al-dirassa's "nahw course" listing Sharh al-Ajurrumiyya then Qatr al-Nada then Shudhur al-Dhahab — [al-dirassa.com](https://al-dirassa.com/en/language-sciences-courses) **UNVERIFIED**, snippet only). These agree with the ladder in the shared task description (mubtadi'/mutawassit/muntahi levels).

### 4.2 Does the ladder order equal linguistic difficulty? What the evidence separates

This is the question that decides the benchmark's design, and the sources converge on a split answer:

1. **Ladder position orders *assumed knowledge*, by definition.** Later rungs presuppose earlier terminology and concepts (the Alfiyyah "assumes" the whole primer plus sarf; a sharh assumes the matn it explains). No source claims ladder position is a *reading* difficulty ranking.
2. **Within matns, ladder order and linguistic difficulty move together** — because later matns are *more* compressed (verse, ellipsis, terminology density), not less. The Alfiyyah is both the "advanced" text and the denser text on every surface feature we measure: versification, term density, compression. Concision does not make a matn easier to read; it makes it easier to *memorize* and harder to *read alone* (Opwis: brevity is for "study and memorization"; Studio Arabiya: "the meter makes memorizing very easy... but makes understanding difficult without commentary").
3. **Between a matn and its own sharh, the order inverts.** The sharh sits *later* on the knowledge ladder (you study it after/with the matn) but is *easier* to process linguistically: it unpacks unknown words, spells out rules, adds examples, uses longer clearer sentences. So on our seven dimensions (vocabulary familiarity, syntax as sentence-level complexity, cohesion, predictability...), **a sharh should score LOWER (easier) than its matn on the same content.** This is a strong, clean prediction — same content, same author tradition, opposite compression — and if our scorer gets it backwards (like it currently does on AraEyebility), the scorer is wrong, not the ladder.
4. **Human difficulty perception itself flattens in classical text** (JEMR: readers stop differentiating readability bands in CA), and BAREC-X's educators needed a separate `content` reason category for knowledge-load. Both support treating "knowledge assumed" and "linguistic processing difficulty" as two scores, with the ladder as the *knowledge* axis and our dimensions as the *processing* axis.
5. **Mukhtasar vs original is a third case**, closer to the matn-sharh inversion than to the matn-matn ladder: al-Zabidi's *Mukhtasar Sahih al-Bukhari* is shorter than *Sahih al-Bukhari* but drops the repetition of isnads and content, so per-word linguistic density rises while required background falls. Predicting the direction here is genuinely uncertain — which makes it the most informative pair family to test.

### 4.3 Candidate pairs and ladders for the benchmark (all content, machine-readable)

All of these are on Shamela (8,538-book dump above, or shamela.ws by title — I verified no individual `book_id`s this session, so **specific ids are UNVERIFIED**; older works are also in OpenITI, searchable by title/author in its releases). Vowelization varies by edition (matns are often fully voweled in Shamela editions; **UNVERIFIED** per book).

| Science | Ladder / pair | Texts | Expected direction |
|---|---|---|---|
| Nahw | matn ladder, same science | الآجرومية *al-Ajurrumiyya* → قطر الندى *Qatr al-Nada* → شذور الذهب *Shudhur al-Dhahab* → ألفية ابن مالك *Alfiyyat Ibn Malik* | later = harder (compression + terms) |
| Nahw | matn vs sharh, same content | ألفية ابن مالك *Alfiyya* vs شرح ابن عقيل *Sharh Ibn Aqil* | **sharh easier** despite later rung |
| Fiqh (Shafi'i) | matn vs sharh | متن أبي شجعة *Matn Abi Shujaʿ* vs its commentaries (Opwis's series covers several) | **sharh easier** |
| Hadith | original vs mukhtasar | صحيح البخاري *Sahih al-Bukhari* vs مختصر صحيح البخاري (الزبيدي) *Mukhtasar* al-Zabidi | uncertain: shorter, denser, less repetition |
| Tafsir | original vs mukhtasar | تفسير ابن كثير *Tafsir Ibn Kathir* vs مختصر تفسير ابن كثير *Mukhtasar Tafsir Ibn Kathir* | mukhtasar shorter/simpler wording |
| Tafsir | classical vs modern simplification | تفسير الطبري *Tafsir al-Tabari* vs التفسير الميسر *al-Tafsir al-Muyassar* (King Fahd Complex committee tafsir, written "to give the plain meaning of every verse **without technical terminology**", fitted in the margins of the Madinah Mushaf — [dar-us-salam listing](https://dar-us-salam.com/languages/arabic/a65-arabic-al-tafseer-al-muyassar.html) **blocked**; consistent across [sifatusafwa.com](https://www.sifatusafwa.com/en/entire-tafsir/tafsir-al-muyassar-king-fahd-qur-an-printing-complex-edition.html) and [tulayhah.wordpress.com](https://tulayhah.wordpress.com/al-tafsir-al-muyassar-translation-index/) snippets, **UNVERIFIED**) | modern simplification much easier (explicit design goal) |
| Quran | fixed anchor | القرآن *the Quran* (Quranic Arabic Corpus, fully voweled) | highest voweled-classical anchor; BAREC already labels it ~13/19 |
| Poetry | pre-Islamic anchor | المعلقات *Hanging Odes* (BAREC labels 16.3/19, highest in BAREC) | hardest anchor in existing labelled data |

Note on expected directions: the two "uncertain/contestable" families (mukhtasar vs original) are the ones where knowledge-difficulty and reading-difficulty pull in opposite directions; if the scorer is to mean anything for book choice, it should track *reading* (processing) difficulty and leave *knowledge* sequencing to the manhaj itself — that is exactly the two-axis conclusion of §4.2.

---

## 5. What I could not find (gaps to state honestly)

- **No readability labels of any kind on classical Islamic texts** beyond what BAREC and AraEyebility already contain. No fiqh/usul/mustalah text has ever been rated on Arabi21, BAREC, CEFR, or any scale.
- **No readability or psycholinguistic study of the matn/sharh/mukhtasar relationship.** The genre scholarship describes the mechanism; nobody has measured it computationally. Our benchmark would be the first.
- **No machine-readable mustalahat lexicons** (§2.5) and **no madhhab classifier** (§3).
- **No study of saj' (rhymed prose) as a readability feature** — only literary history.
- **Nothing from Taha/Arabi21 on classical texts**: the 19-level rubric tagged ~9,000 modern children's books ([arab-data report](arabic-data-agy.md)); BAREC reused the framework, and BAREC's classical sources (Quran, Hadith, odes) are its only application to classical text.

---

## 6. Link verification log

- **Loaded (opened this session):** doi.org/10.3390/jemr18040030 (JEMR eye-tracking, full text); reference-global.com PDF of johd.418 (morphology domain sensitivity, full text incl. results tables); arxiv.org/abs/2601.16138 (era classification, abstract page); arxiv.org/pdf/2501.13944 (Fanar 1.0, PDF text); arxiv.org/pdf/2603.16397 (Fanar 2.0, PDF text); arxiv.org/html/2308.16149 (Jais, HTML); arxiv.org/abs/2410.08674 (BAREC guidelines, abstract page); aclanthology.org/2025.law-1.30.pdf (BAREC LAW paper, partial scan); github.com/CAMeL-Lab/Camel_Arabic_Frequency_Lists (+ raw LICENSE.txt: CC BY-SA 4.0); huggingface.co/CAMeL-Lab/bert-base-arabic-camelbert-ca (incl. variant/size table); eprints.whiterose.ac.uk KSUCCA design paper (PDF, incl. genre tables); sourceforge.net/projects/tashkeela/ (GPLv2, 75.6M words); sourceforge.net/projects/ksucca-corpus/ (unvoweled, free download); huggingface.co/datasets/mhaamh19/shamela_books_text_full (gated card: 40 categories, 8,538 books); usul.ai (genre counts); cdn.techscience.cn CMC 2019 genre-identification PDF; islamiclaw.blog Opwis commentary post (full text); studioarabiya.com (two ladder articles, full text); corpus.quran.com/download/ (page loads, JS-rendered); openiti.org/documentation/; raw.githubusercontent.com DARES README (no subject list on it); arxiv.org/abs/2608.20364 (hadith LLM review, abstract page).
- **Blocked / not opened (claims marked UNVERIFIED):** link.springer.com (hadith NLP survey; Quranic NLP review — both refuse scripts); openhumanitiesdata.metajnl.com johd.418 and johd.409 (site times out; PDF mirror of 418 loaded instead); arxiv.org/abs/2307.09630 and arxiv.org/html/2606.16629 (network failure); malikifiqhqa.com and ijtihadnet.com and dar-us-salam.com (refuse automated reading); pmc.ncbi.nlm.nih.gov Tashkeela article (returned no content); sciencedirect.com Sanadset; archive.org and sifatusafwa.com and damas.nur.nu and islamic-laws.com glossaries (not opened); brill.com Arabica mukhtasar paper (not opened); arXiv Jais 2/3 papers (snippet only); shamela.ws itself (not opened); al-dirassa.com, kalimah-center.com, arfadia.com (snippets only).
- **From local data / earlier reports (already verified there):** BAREC source-level figures (arabic-data-agy.md §4.5); BAREC-X reason categories (arabic-data-agy.md §4.4); Camel Morph MSA-only scope and JEMR/PPM-classifier context (arabic-methods-glm.md §§3–5).

---

## Most useful for us

1. **The matn-vs-sharh inversion prediction (§4.2–4.3)**: same content, opposite compression — the sharh should score *easier* while sitting *later* on the knowledge ladder. It is the sharpest possible test of whether our score measures reading difficulty rather than convention, and we can build it entirely from Shamela/OpenITI texts today.
2. **JEMR 2025 eye-tracking (§1.1)**: the only direct measurement of classical-text processing — CA costs ~30% more fixations, rare roots and tashkeel lengthen gaze, and human sensitivity to readability levels *flattens* in CA, which explains our AraEyebility inversion and warns against level-anchoring on classical books.
3. **CAMeL CA frequency list + CAMeLBERT-CA (§2.2–2.3)**: an openly licensed classical vocabulary list (2.4M types, CC BY-SA 4.0) and a variant-matched encoder, so our vocabulary and surprisal measures stop judging classical books with MSA/news training.
4. **The Shamela category dump (§2.1, §3)**: 8,538 full books pre-labelled with 40 subject categories — the raw material for the pair benchmark, for by-science terminology-density features (§2.5's build-it-yourself mustalahat), and for a genre classifier, all in one gated-but-free dataset.
5. **The morphology domain-sensitivity benchmark (§1.3)**: quantified proof that MSA analyzers (CAMeL included) collapse to ~0.60 stem accuracy on hadith/fiqh prose — a concrete correction for how much to trust our morphology and ambiguity dimensions on classical books.
