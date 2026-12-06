# Arabic Labelled Data for Scoring and Checking Difficulty

This report covers Arabic datasets, graded libraries, and leveling systems that can add to or replace BAREC when fitting and checking `book_difficulty/`. It skips background already in [`doc/research/difficulty-dimensions.md`](../difficulty-dimensions.md) and focuses on what each source holds, who rated it, whether it has tashkeel or dialect, its legal licence and download path, and how it helps our four main Arabic gaps:

1. **Syntax dominates BAREC (0.70 weight vs 0.14 vocabulary):** BAREC levels track sentence length closely, while whole-book sentence length in Arabic depends heavily on punctuation.
2. **Vocabulary (`wordfreq` `n95`) barely moves in BAREC (`ρ ≈ 0.05`–`0.10`):** news-trained word counts mark everyday words as rare and overlook learner difficulty.
3. **Tashkeel, LM surprise, and dialect flip backward in BAREC:** BAREC's voweled texts are mostly the Quran, Scripture, classical poetry, and WikiNews; its dialect text is mostly children's songs.
4. **Thin whole-book Arabic checks:** only 7 joined BAREC sources and one classical book were tested so far.

Unless noted otherwise, all numbers, column names, diacritic shares, licences, and HTTP statuses below were checked directly in this session. Anything not directly confirmed is marked **UNVERIFIED**.

---

## Quick comparison of downloadable datasets

| Name | Unit & size | Labels & scale | Raters | Voweled (diacritics %) | Variety | Licence | Access URL | Main use for us |
|---|---|---|---|---|---|---|---|---|
| **SAMER Simplification Corpus** | 15 novels (~10K words each; 4,289 para; 3 parallel versions = 479K words total) | 3 levels (`Original`, `L4` Gr 6–8, `L3` Gr 4–5) + word tags 1–5 | 3 Arabic computational linguists | Lightly voweled / unvoweled | MSA | NYU non-commercial research licence | [NYUAD page](https://camel.abudhabi.nyu.edu/samer-simplification-corpus/) (Google Form); splits + lexicon on [GitHub](https://github.com/CAMeL-Lab/samer-arabic-readability) (`MIT`) | **Top whole-book check:** 15 matched book triples (`Orig > L4 > L3`) |
| **SAMER Lexicon** | 26,578 lemmas (v1.0) / 40,000 lemmas (v2.0) | 5 readability levels (1–5) | 3 native annotators (Egypt, Syria, Saudi) | Lemmas with diacritics | MSA | `MIT` (v1.0 in repo); NYU non-commercial (v1.0/v2.0 page) | [GitHub TSV](https://github.com/CAMeL-Lab/samer-arabic-readability); [NYUAD page](https://camel.abudhabi.nyu.edu/samer-readability-lexicon/) | Fixes weak `wordfreq` `n95` vocabulary signal |
| **BAREC-LexRank / LexBench** | 36,000 lemma pairs; continuous lexicon of open-class lemmas | Pairwise easier/harder -> ranked score | 6 Arabic educators | Lemmas | MSA | `CC BY-SA 4.0` (HF gated) | [BAREC-LexRank](https://huggingface.co/datasets/CAMeL-Lab/BAREC-LexRank); [BAREC-LexBench](https://huggingface.co/datasets/CAMeL-Lab/BAREC-LexBench) | Ranked lemma difficulty to replace or supplement `wordfreq` |
| **DLIFLC GLOSS** | 1,364 Arabic lessons (269 reading, 1,095 listening; ~100–400w passages) | ILR `1` to `3+` (≈ CEFR A2–C1) | US DLI L2 experts | Mostly unvoweled (MSA `0.57%`) | MSA (488) + 6 dialects (876) | US govt portal; source articles carry original publisher copyright | [gloss.dliflc.edu](https://gloss.dliflc.edu/) | Best adult-L2 benchmark across MSA and 6 dialects |
| **Khallaf & Sharoff (Gloss split)** | 2,747 sentences from GLOSS (mean 33.1 words) | CEFR `A1.1`–`B2` (projected from doc ILR) | Projected from GLOSS DLI experts | Unvoweled (`0.57%`) | MSA | No `LICENSE` file in repo (research-only) | [GitHub](https://github.com/Nouran-Khallaf/Arabic-Readability-Corpus) (`Gloss_corpus.csv`) | Ready CSV of L2-graded MSA sentences |
| **ReadMe++ Arabic** | 1,945 sentences (mean 38.4w; + `Paragraph` col 48.4w), 18 domains | CEFR `1`–`6` (`A1`–`C2`) | 3 fluent/native speakers trained on CEFR (not learners) | Mostly unvoweled (`0.62%`; Poetry voweled) | MSA + adult dialect (`User Reviews` 200, `Social Media` 41) + Poetry (46) | `CC BY-NC-SA 4.0` (data) / `MIT` (code) | [GitHub](https://github.com/tareknaous/readme); [HF mirror](https://huggingface.co/datasets/UniversalCEFR/readme_ar) | Adult dialect rated `B1`–`B2` (unlike BAREC songs); overlaps 1,371 sents in BAREC |
| **AraEyebility Corpus** | 587 paragraphs (57,617 words, mean 98.2w) from 92 books | 3 levels (`Easy` 356, `Med` 199, `Diff` 32) + eye-tracking gaze | 15 native adult readers (gaze) + labels | Lightly voweled (`6.61%`) | MSA (442 para) + Classical (145 para) | `CC BY-NC 4.0` | [Harvard Dataverse](https://doi.org/10.7910/DVN/P5WPNS) (open API/files); [HF](https://huggingface.co/datasets/IbtehalSB/AraEyebility_Corpus) (gated) | Real book paragraphs (MSA + Classical prose) + human reading times |
| **DARES 2.0** | 13,870 textbook passages (mean 70.6w) | 12 grades (`G1`–`G12`) + 4 tiers (`EE`–`HS`) + 3 annotator cols | Curriculum grade + 3 annotators | Stripped (`0.00%`) | MSA (schoolbooks, skewed to High School) | `Apache-2.0` | [GitHub](https://github.com/ArabicNLP-UK/DARES-Readability-Dataset) | Unvoweled MSA school passage check without poetry/song confounds |
| **Hindawi / Arabic E-Book Corpus** | 1,745 books (81.5M words; full catalog on Safahat has 3,350 books) | 25 publisher subject tags (`children.stories`, `novels`, etc.); **no reading levels** | None | Mixed | MSA & Classical | `CC BY 4.0` (`mohres`); `CC BY-NC 4.0` (`alielfilali01`) | [mohres HF](https://huggingface.co/datasets/mohres/The_Arabic_E-Book_Corpus); [Safahat](https://www.safahat.org/books/categories/children.stories/) | Supplies full book texts for BAREC's 263 Hindawi books & SAMER's 15 novels |
| **StoryWeaver Arabic** | 538 children's books (`L1`: 207, `L2`: 150, `L3`: 94, `L4`: 41) | 4 publisher levels (`1`–`4`) | Publisher/translators | Heavily voweled | MSA | `CC BY 4.0` (stories) | [Catalog](https://storyweaver.org.in/en/stories?language=Arabic); metadata API open, PDFs need free login | Voweled easy-end book check (`L1`–`L4`) |
| **Global Storybooks Arabic** | 40 illustrated children's stories | 5 levels (`1`–`5`) | Project levelers | Heavily voweled (`45.9%` on sample `0001`) | MSA | Repo `MIT`; story CC version `UNVERIFIED` on Arabic About page | [Site](https://global-asp.github.io/storybooks-arabic/); [GitHub](https://github.com/global-asp/storybooks-arabic) | Open static HTML/PDF beginner check (`L1`–`L5`) with heavy tashkeel |
| **BAREC-10M & BAREC-X** | BAREC-10M: 10M words / 20,535 docs; BAREC-X: 1,793 sents | 19 levels (auto outside v1.0) + 6-dimension reasons (`BAREC-X`) | Doc labels manual; sentence scores auto outside v1.0; `BAREC-X` by 3 educators | Mixed | MSA (+ Classical/songs from v1.0) | `CC BY-SA 4.0` | [BAREC-10M](https://huggingface.co/datasets/CAMeL-Lab/BAREC-10M); [BAREC-X](https://huggingface.co/datasets/CAMeL-Lab/BAREC-X) | `BAREC-10M` for book length/vocab anchors; `BAREC-X` to audit dimension reasons |
| **Hermena et al. (2021)** | Gaze CSVs for same sentences with (`D`) vs without (`nd`) diacritics | Eye-tracking measures (dwell, fixation, regression) | Native adult skilled readers | Paired `D` vs `nd` (raw Arabic text missing in OSF CSVs) | MSA | `CC BY 4.0` (`PLOS ONE`) | [OSF](https://doi.org/10.17605/OSF.IO/FS3Y4); [Paper](https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0259987) | Shows skilled-native crowding effect; not directly usable without stimuli strings |
| **OSMAN UN Corpus** | 73,000 parallel UN sentences & docs (`EN`, `AR`, `ART` auto-voweled) | **None** (no human Arabic difficulty labels) | None | Paired `AR` (`0%`) vs `ART` (Mishkal auto-voweled) | MSA (UN) | No `LICENSE` file in repo | [GitHub](https://github.com/drelhaj/OsmanReadability) | Pipeline stability check under diacritization only; no difficulty target |

---

## 1. Whole books and long texts with a level

### 1.1 Open, legally downloadable leveled books and long texts

#### SAMER Arabic Text Simplification Corpus + SAMER Readability Lexicon
- **Paper & hub:** [Alhafni et al., LREC-COLING 2024](https://aclanthology.org/2024.lrec-main.1398/) (`[200]`); [Liberato et al., ArabicNLP 2024](https://aclanthology.org/2024.arabicnlp-1.5/) (`[200]`); [Al Khalil et al., LREC 2020](https://aclanthology.org/2020.lrec-1.373/) (`[200]`); [SAMER Google Site](https://sites.google.com/nyu.edu/samer) (`[200]`; `http://samer.camel-lab.com/` redirected on our network and `https://camel.abudhabi.nyu.edu/samer/` returned `404`).
- **What it contains:** The first ~10,000 words (by chapter boundaries) of **15 Hindawi Arabic fiction novels** — 14 from 1865–1955 plus Ibn Tufail's *Hayy Ibn Yaqzan* (1150) — divided into **4,289 paragraphs** and **20,603 punctuated fragments**. Every novel has three parallel book-length versions:
  - **Original:** 159,265 words
  - **Level 4 (simplified for Grades 6–8):** 159,677 words
  - **Level 3 (simplified for Grades 4–5):** 160,149 words
  - Novels included (from Table 3 of the LREC-COLING 2024 paper): *Hayy Ibn Yaqzan* (1150), *The Forest of Truth* (1865), *Ladiyas* (1899), *The Tripartite Alliance of the Animal Kingdom* (1904), *Cyrus the Great* (1905), *Broken Wings* (1912), *Zaynab* (1913), *The Pearl Tree* (1914), *Ibrahim Al-Katib* (1931), *A Revolution in Hell* (1938), *Sara* (1938), *The Knight of Beni Hamdan* (1945), *On Bab Ziwaila* (1951), *Human Examples* (1955), and *This Crown* (1955).
  - The companion GitHub repository [`CAMeL-Lab/samer-arabic-readability`](https://github.com/CAMeL-Lab/samer-arabic-readability) (`[200]`) also holds the 15 original novels split by chapter (`data/splits/train/0`..`14`, `dev`, `test`) with word-level 0–5 tags (`#١#الفصل ...`), punctuated fragment CSVs (`all_train_aligned.csv`, `all_dev_aligned.csv`, `all_test_aligned.csv`), and `SAMER-Readability-Lexicon.tsv` (26,578 lemmas, v1.0).
- **Who rated it:** Three native Arabic-speaking computational linguists hired via Ramitechs created and verified the Level 4 and Level 3 rewrites using SAMER's word-level readability lexicon (which itself was rated in triplicate by annotators from Egypt, Syria, and Saudi Arabia).
- **Vowels & variety:** MSA fiction, mostly unvoweled/lightly voweled (no dialectal texts).
- **Licence & access:**
  - Full 3-way parallel simplification corpus: request via the Google Form linked on [camel.abudhabi.nyu.edu/samer-simplification-corpus](https://camel.abudhabi.nyu.edu/samer-simplification-corpus/) (`[200]`), under NYU's custom **non-commercial research-only licence** (no redistribution, modification, or sublicensing).
  - Word-tagged chapters + v1.0 lexicon (26,578 lemmas): direct download from [`CAMeL-Lab/samer-arabic-readability`](https://github.com/CAMeL-Lab/samer-arabic-readability) under **MIT** (`LICENSE` file checked via GitHub API).
  - Expanded Lexicon v2.0 (40,000 lemmas): available via [camel.abudhabi.nyu.edu/samer-readability-lexicon](https://camel.abudhabi.nyu.edu/samer-readability-lexicon/) (`[200]`) under the NYU non-commercial licence.
- **How it helps us:** This is our strongest whole-book testbed. Across **45 book-length texts** (15 matched triples of ~10K words), `Original > Level 4 > Level 3` isolates vocabulary and simplification difficulty while holding story, genre, and punctuation habits nearly constant. `SAMER-Readability-Lexicon.tsv` also gives us an immediate alternative to `wordfreq` for Arabic lemma difficulty.

#### StoryWeaver (Pratham Books) Arabic
- **What it contains:** **538 Arabic children's books** listed in the live catalog API (`https://storyweaver.org.in/api/v1/books-search?languages[]=Arabic` `[200]`): **Level 1** (207 books), **Level 2** (150), **Level 3** (94), **Level 4** (41), plus 46 readalong/other entries. Unit: short illustrated whole books.
- **Who rated it:** Publishers, educators, and translators leveling stories for early-grade children.
- **Vowels & variety:** Heavily voweled MSA (e.g., `النَّحْلَةُ والفِيلُ`).
- **Licence & access:** Stories are published under **CC BY 4.0**. Web catalog: [`storyweaver.org.in/en/stories?language=Arabic`](https://storyweaver.org.in/en/stories?language=Arabic) (`[200]`). The search and story-detail JSON APIs are open (`200`), while `/read` returns `401` and PDF/EPUB downloads require logging into a free account.
- **How it helps us:** Gives ~500 open, voweled whole books on a clean 1–4 progression for the beginner end of our scorer, though picture books are short (tens to hundreds of words) and do not cover adult novels.

#### Global Storybooks Arabic
- **What it contains:** **40 illustrated children's stories** adapted from African Storybook, graded across **Levels 1–5** (counts from level tags on the Arabic index: Level 1 has 16 stories, Level 2 has 12, Level 3 has 9, Level 4 has 5, Level 5 has 3 — total tag hits >40; exact per-level file count `UNVERIFIED`).
- **Who rated it:** Project translators/levelers for primary schoolchildren and bilingual families.
- **Vowels & variety:** Heavily voweled MSA (measured **45.9% diacritics per Arabic letter** on story `0001`).
- **Licence & access:** Website source code on [`github.com/global-asp/storybooks-arabic`](https://github.com/global-asp/storybooks-arabic) (`[200]`) carries an **MIT** licence, with static story pages and PDF links directly inside `stories/ar/` (`0001`..). Live portal: [`global-asp.github.io/storybooks-arabic/`](https://global-asp.github.io/storybooks-arabic/) (`[200]`); global hub: [`globalstorybooks.net`](https://globalstorybooks.net/) (`[200]`). The Arabic [About page](https://global-asp.github.io/storybooks-arabic/about/) (`[200]`) states the 40 stories come from Saide's African Storybook under an open licence, though the exact CC version number is not printed on the Arabic About page (**UNVERIFIED**).
- **How it helps us:** Tiny, clean, fully open beginner check (Levels 1–5) with real human-placed tashkeel.

#### Global Digital Library (GDL) & Bloom Library
- **What they contain:** Open-access early-grade Arabic children's storybooks (decodable and leveled readers in MSA). Exact Arabic book counts and bulk API access are **UNVERIFIED** (`api.digitallibrary.io` failed DNS lookup; `api.bloomlibrary.org/v1/books?lang=ar` returned `401 Unauthorized`).
- **Who rated it:** Literacy NGOs and community uploaders (child grades / early reading levels).
- **Vowels & variety:** MSA children's picture books (mixed/heavy tashkeel, **UNVERIFIED** across the full collection).
- **Licence & access:** CC-licensed (varies by book, typically CC BY on GDL and uploader-chosen CC licences on Bloom). Web portals load (`https://www.digitallibrary.io/` `[200]`, `https://bloomlibrary.org/language:ar` `[200]`) for manual individual PDF/EPUB downloads.
- **How they help us:** Useful only as extra easy-end children's books if needed; harder to harvest in bulk than Global Storybooks or StoryWeaver.

#### Hindawi Foundation / Safahat.org & OpenITI (open full books, **no difficulty levels**)
- **Hindawi / Safahat:** `https://www.hindawi.org/en` (`[200]`) now redirects its Arabic book catalog to [`safahat.org`](https://www.safahat.org/books/categories/children.stories/) (`[200]`, 3,350 books total; `/copyright/` timed out). Books have **25 subject tags** (`children.stories`: 28 books on Safahat; `novels`: 497; `detective.fiction`: 175; `science.fiction`: 79; `philosophy`: 454; `literature`: 546), **not age or reading-level tags**. Three Hugging Face dumps exist:
  1. [`mohres/The_Arabic_E-Book_Corpus`](https://huggingface.co/datasets/mohres/The_Arabic_E-Book_Corpus) (`[200]`, **CC BY 4.0**, 1,745 books / 81.5M words from 2008–2024, with `cateogy`, `category.main`, `wc`, `translation`, `origpubdate`; note original SND/Researchdata.se links in the card returned `404`).
  2. [`alielfilali01/Hindawi-Books-dataset`](https://huggingface.co/datasets/alielfilali01/Hindawi-Books-dataset) (`[200]`, **CC BY-NC 4.0**, 3,000+ books / 49,821 chapters).
  3. [`nomeda-lab/hindawi-arabic-sections`](https://huggingface.co/datasets/nomeda-lab/hindawi-arabic-sections) (`[200]`, **no licence tag**, 3,265 books / 52,830 sections, **tashkeel stripped**).
- **OpenITI ([openiti.org](https://openiti.org/) `[200]`):** Large open repository of premodern Classical Arabic books; **no reading-level or age tags**.
- **How they help us:** They do not bring their own levels, **but** Hindawi books are the exact source for **263 unique book titles in BAREC v1.0** (`Source == 'Hindawi'`), all **15 novels in SAMER**, and part of **AraEyebility's 92 books**. Because `mohres/The_Arabic_E-Book_Corpus` is `CC BY 4.0`, we can legally fetch full book texts for BAREC's Hindawi books instead of judging books from short BAREC excerpts.

### 1.2 Commercial graded libraries, leveling systems, and schoolbooks

Every commercial Arabic leveled library named in the request targets modern copyrighted trade children's books or proprietary curricula. **None release bulk downloadable book texts, and none of their level lists can be legally matched to Hindawi/public-domain books** because the catalogs do not overlap (Hindawi/Safahat `children.stories` holds only 28 older/open titles).

| System / platform | Scale & content | Raters | Vowels & variety | Licence & access (checked status) | Can a title+level list be matched to legal open texts? |
|---|---|---|---|---|---|
| **Arabi21 / Hanada Taha-Thomure** | 19-level rubric (~9,000 leveled children's books cited in BAREC LAW 2025 paper) | Teachers / literacy experts | Full tashkeel early -> unvoweled; MSA | Proprietary educational directory; [rubric page](https://hanadataha.com/groundbreaking/lveling-system/) `[200]`, [arabthought.org](https://arabthought.org/) `[200]` (`/en/arabi21` returned `404`) | **No** — indexes commercial trade children's books; BAREC already brings this 19-level scale to open texts. |
| **Miqyas Al Dhad** (Alef + MetaMetrics) | Rasch scale calibrated on 70M+ words, 8,000+ texts, ~110K students | Empirical student testing + automated analyzer | MSA | Proprietary; [text analyzer](https://www.miqyasaldhad.com/en/text-analyzer) `[200]` requires login (`?showLogin=true`), `/en/find-a-book` `[404]`. [Terms PDF](https://www.miqyasaldhad.com/legals/termsOfUse.en.pdf) `[200]` restricts use to personal/domestic viewing (no commercial use or automated extraction). | **No** — closed catalog, and scraping/automated scoring against the analyzer violates their Terms of Use. |
| **I Read Arabic** (Little Thinking Minds) | 23 levels, K–12 leveled books & EGRA skills | Pedagogical leveling team | Full -> partial -> unvoweled; MSA | Commercial school/family subscription; [main site](https://www.ireadarabic.com/) `[403]`, [free portal](https://free.ireadarabic.com/ar/) `[200]` JS app; no open bulk dataset | **No** — proprietary illustrated children's stories. |
| **Kutubee** | 1,700+ leveled stories on Arabi21 levels | Arabi21-aligned team | MSA (+ English) | Commercial subscription; [kutubee.com](https://kutubee.com/) `[200]`; closed texts, no open bulk level list | **No** — copyrighted partner books. |
| **Asafeer / 3asafeer** | Leveled picture to chapter books | Educators / editors | MSA | Subscription paywall; [books page](https://3asafeer.com/index.php?page=books) `[200]`; browsable blurbs only | **No** — closed proprietary books. |
| **Nahla wa Nahil** | K–9 Arabic reading library on Arabi21 levels | Arabi21-aligned team | MSA | Commercial school/parent platform; [nahlawanahil.com/en](https://www.nahlawanahil.com/en) `[200]`; closed texts | **No** — copyrighted Scholastic/Rosen/Arab publisher titles. |
| **We Love Reading** | Original read-aloud children's books leveled with Arabi21 | Arabi21 partnership | MSA | Copyrighted charity publications; [partnership page](https://welovereading.org/we-love-reading-and-the-arab-thought-foundation-partnership/) `[200]`; no open text dump | **No** — closed texts. |
| **Lingualism Graded Readers** | Adult-L2 short story readers with CEFR tags & audio (MSA, Egyptian, Levantine, Tunisian, Moroccan) | L2 teachers / authors | Staged tashkeel (often sold with & without vowels); MSA + dialects | Paid copyrighted eBooks/PDFs; [lingualism.com](https://lingualism.com/) `[200]` & [blog](https://lingualism.com/blogs/the-lingualism-blog/how-to-use-graded-readers-to-learn-any-language) `[200]` (`/collections/arabic` returned `429`) | **Private check only** — cannot redistribute, **but** a buyer could score purchased PDFs locally to sanity-check adult-L2 CEFR, dialect, and +/- tashkeel behavior. |

**School textbooks by grade:** Open textbook corpora exist in **DARES 1.0/2.0** (Saudi Grades 1–12, see §4) and **Emarati Curriculum** inside BAREC v1.0 (35 textbooks / 126 docs across Grades 1–12 with grade numbers in the `Book` field). Jordan's **JSTC** (2026) is kept private for copyright, and Morocco's **MoSAR** (2019) is not openly hosted.

---

## 2. Learner-rated or CEFR-labelled Arabic

There is **no public dataset where L2 learners themselves rate Arabic reading passages or take open comprehension tests**. Instead, available L2/CEFR datasets fall into two groups: **L2-curriculum benchmarks graded by L2 instructors** (GLOSS) and **general-text corpora rated on CEFR by native/fluent speakers** (ReadMe++), plus learner-written essays (ZAEBUC, ALC — which reflect writer level rather than reading difficulty).

### 2.1 DLIFLC GLOSS (Global Language Online Support System)
- **What it contains:** Authentic reading and listening lessons for adult foreign-language learners, counted live via `LessonJSON.aspx` on [`gloss.dliflc.edu`](https://gloss.dliflc.edu/) (`[200]`):
  - **Arabic-MSA:** **264 reading lessons** (`ILR 1+`: 33, `2`: 26, `3`: 84, `3+`: 71; remaining 50 at other/unlisted levels) + 224 listening lessons = **488 lessons**.
  - **Six regional dialects (mostly listening with transcripts, almost no reading):** Levantine (0 reading, 244 listening), Iraqi (0, 213), Egyptian (0, 168), Yemeni (0, 122), Sudanese (3 reading at ILR `2`, 76 listening), Gulf (2 reading at ILR `2`, 48 listening). Total across all 7 Arabic varieties: **1,364 lessons** (269 reading, 1,095 listening).
  - Unit: passage/article (~100–400 words) with comprehension exercises. Scale: **ILR `1` to `3+`** (maps cleanly to CEFR A2–C1).
- **Who rated it:** US Defense Language Institute L2 curriculum experts grading texts for **adult L2 learners**, not schoolchildren.
- **Vowels & variety:** MSA reading texts are mostly unvoweled (`0.57%` diacritics in Khallaf's extract); covers both MSA and 6 spoken dialects on the same ILR scale.
- **Licence & access:** Free public US government instructional portal ([`gloss.dliflc.edu`](https://gloss.dliflc.edu/) `[200]`). While government-authored lesson wrappers are public, each lesson embeds authentic third-party Arabic articles/audio whose original copyright belongs to their publishers — usable for local evaluation, not safe to redistribute as a scraped corpus.
- **How it helps us:** Our best **adult-L2** check. It avoids native-school grade biases and tests whether our scorer agrees with L2 proficiency levels rather than children's school grades.

### 2.2 Khallaf & Sharoff (2021) Arabic CEFR Readability Corpus
- **Paper & repo:** [Khallaf & Sharoff, WANLP 2021](https://aclanthology.org/2021.wanlp-1.11/) (`[200]`); [`github.com/Nouran-Khallaf/Arabic-Readability-Corpus`](https://github.com/Nouran-Khallaf/Arabic-Readability-Corpus) (`[200]`).
- **What it contains:** Three CSV files directly downloadable from GitHub:
  - `Gloss_corpus.csv`: **2,747 sentences** (mean **33.1 words**) extracted from GLOSS reading passages, mapped from ILR `1`–`4` to CEFR: `A1.1` (419), `A1.2` (189), `A2` (697), `B1.1` (449), `B1.2` (876), `B2` (117). (Paper README mentions 2,747 sentences across A1.1–B2.)
  - `ALC_corpus.csv`: **9,117 sentences** from the Arabic Learner Corpus — **caution:** these are **essays written by L2 students**, not reading texts for learners.
  - `Wiki_corpus.csv`: **8,415 sentences** (>15 words) sampled from the Leeds I-AR web corpus and all labeled `C` automatically without human reading ratings.
  - (*Al-Kitaab* textbook data used in the paper is excluded due to copyright.)
- **Who rated it:** Document-level ILR/student levels mapped down to sentences via length/containment filtering and ML re-annotation heuristics.
- **Vowels & variety:** `Gloss_corpus.csv` is unvoweled MSA (**0.57% diacritics** measured directly).
- **Licence & access:** Open CSVs on [GitHub](https://github.com/Nouran-Khallaf/Arabic-Readability-Corpus), **no `LICENSE` file** in the repository (research use only).
- **How it helps us:** `Gloss_corpus.csv` alone gives a clean, ready-to-load 2,747-sentence L2-graded MSA test set (skip `ALC_corpus.csv` and `Wiki_corpus.csv` for reading calibration).

### 2.3 ReadMe++ Arabic
- **Paper & access:** [Naous et al., EMNLP 2024](https://aclanthology.org/2024.emnlp-main.682/) (`[200]`, [arXiv](https://arxiv.org/abs/2305.14463) `[200]`); [`github.com/tareknaous/readme`](https://github.com/tareknaous/readme) (`[200]`); [`huggingface.co/datasets/UniversalCEFR/readme_ar`](https://huggingface.co/datasets/UniversalCEFR/readme_ar) (`[200]`).
- **What it contains (verified directly on `readme_ar_{train,val,test}.xlsx`):** **1,945 Arabic sentences** (`train` 1,543, `val` 196, `test` 206; mean **38.4 words**), each paired with its surrounding `Paragraph` context (mean **48.4 words**), spanning **18 domains / 45 sub-domains**: Wikipedia (430), User Reviews (200: Books/Hotels/Products/Restaurants), News Articles (190), Books (166: Novels 50, Children Stories 50, History 40, Biographies 26), Guides (141), Speech (84), Legal (82), Research & Innovation (81), Dialogue (78), Captions (77), Statements (70), Policies (67), Community Websites (67), Entertainment (50), Poetry (46), Social Media / Twitter (41), Educational Resources (40), Textbooks (35).
- **Labels & scale:** **CEFR 1–6** (`1/A1`: 81, `2/A2`: 252, `3/B1`: 514, `4/B2`: 565, `5/C1`: 350, `6/C2`: 183).
- **Who rated it (important catch):** Rated by **3 fluent/native speakers** (one paper author + two university students/Prolific annotators trained on CEFR descriptors), **not L2 learners**.
- **Vowels & variety:** Measured **0.62% diacritics** overall (virtually unvoweled except `Poetry`). Mostly MSA, **plus genuine adult dialect** in `User Reviews` (Egyptian/Levantine/Gulf reviews rated `3`–`4` / B1–B2) and `Social Media` (41 tweets), and Classical verse in `Poetry` (46).
- **Licence:** Data is **CC BY-NC-SA 4.0** (code repo is `MIT`).
- **Overlap with BAREC:** **1,371 of these sentences (88 docs)** are already inside BAREC v1.0 (`Source == 'ReadMe++'`), re-rated on BAREC's 1–19 scale.
- **How it helps us:** Gives a balanced CEFR-labelled check across 18 adult domains and **fixes BAREC's dialect confound** by putting adult dialectal writing at B1–B2 instead of children's songs.

### 2.4 UniversalCEFR and other L2/CEFR resources
- **UniversalCEFR ([EMNLP 2025](https://aclanthology.org/2025.emnlp-main.491/) `[200]`, [arXiv](https://arxiv.org/abs/2506.01419) `[200]`, [HF org](https://huggingface.co/UniversalCEFR) `[200]`, [GitHub org](https://github.com/UniversalCEFR) `[200]`):** Standardizes CEFR data across 13 languages, **but for Arabic holds only two human-rated datasets**:
  1. `UniversalCEFR/readme_ar` (`[200]`, `CC BY-NC-SA 4.0`): the same 1,945 ReadMe++ sentences above.
  2. `UniversalCEFR/zaebuc_ar` (`[200]`, `CC BY-SA 4.0` in JSON / `CC BY-NC-SA 4.0` on HF card; from [Habash & Palfreyman, LREC 2022](https://aclanthology.org/2022.lrec-1.9/) `[200]` and [ZAEBUC site](https://sites.google.com/view/zaebuc/home) `[200]`): **215 bilingual undergraduate essays** (CEFR `A2`: 7, `B1`: 111, `B2`: 80, `C1`: 11, `Unassessable`: 6). **Caveat:** writer proficiency essays, and 100 ZAEBUC docs are already inside BAREC v1.0.
  - (`UniversalCEFR/ComplexityMT` `[200]` contains 2026 machine-translation outputs across CEFR levels, not natural Arabic reading texts.)
- **Other L2/CEFR items (not usable for fitting today):**
  - **Saddiki et al. (2018)** ([NLPTEA/ACL 2018](https://aclanthology.org/W18-3703/) `[200]`): 576 L2 documents (186,125 tokens, 4 ILR bands from GLOSS + textbooks) + 27,688 L1 documents (6.9M tokens, [Al Khalil et al. 2018](https://aclanthology.org/L18-1366/) `[200]`). **Not publicly released** (marked `NR` in BAREC-10M's Table 1).
  - **Forsyth (2014)** (BYU thesis, cited in BAREC Guidelines `[200]`): 179 DLI L2 documents across 5->3 ILR bands; corpus not publicly released (direct BYU thesis URL **UNVERIFIED**).
  - **Al Jazeera Learning Arabic:** `https://learning.aljazeera.net/en` failed DNS lookup (`Name or service not known`) when checked; availability of downloadable graded lessons is **UNVERIFIED**, and texts are copyrighted news media.
  - **KSGAAL Hamza test:** [`ksaa.gov.sa`](https://ksaa.gov.sa/) (`[200]`; `hamza.ksaa.gov.sa` DNS failed) runs CEFR A2–C1 Arabic tests, but passages are **not released as a corpus**.
  - **Arabic Learner Corpus ([arabiclearnercorpus.com](https://www.arabiclearnercorpus.com/) `[200]`):** L2-written student essays (not reading passages); 16 docs are already in BAREC.
  - **Soliman & Familiar (2024) Arabic CEFR Vocabulary Profile:** [`doi.org/10.2458/cms.6483`](https://doi.org/10.2458/cms.6483) (blocked behind anti-bot check, cited in BAREC Guidelines `[200]`): 1,200 A1–A2 multi-dialectal words (vocabulary list, not reading passages).

---

## 3. Corpora where tashkeel and dialect are not tied to genre

**Key finding:** There is **no public Arabic corpus with human readability ratings on the same texts with and without tashkeel**, and **no public leveled corpus of MSA novels containing dialect dialogue**. Every public readability dataset either strips diacritics (`DARES`, `JSTC`), barely has any (`ReadMe++` `0.62%`, `Khallaf GLOSS` `0.57%`), or ties heavy diacritics to Quran/Scripture/Poetry/WikiNews (`BAREC`, `AraEyebility`).

### 3.1 Same text with and without diacritics
- **Hermena et al. (2021) — Eye-Tracking on Diacritized vs Undiacritized Sentences:**
  - **Source & access:** *PLOS ONE* paper ([`10.1371/journal.pone.0259987`](https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0259987) `[200]`, `CC BY 4.0`); data on [OSF (`10.17605/OSF.IO/FS3Y4`)](https://doi.org/10.17605/OSF.IO/FS3Y4) (`[200]`, `Freq x Diac data.csv`, `Length x Diac data.csv`, `Predic - Diac data.csv`, `FLP-D Code.R`).
  - **What it contains:** Controlled eye-tracking measurements comparing the **exact same Arabic sentences diacritized (`D`) vs undiacritized (`nd`)** across word frequency, length, and predictability manipulations.
  - **Who & what it shows:** Skilled adult native readers (where full diacritics cause slight visual crowding rather than helping).
  - **Why it falls short for fitting:** Inspected the OSF CSV directly — it stores participant gaze times and numeric `basic_sentence` IDs, **without the Arabic sentence text strings** (so our pipeline cannot score the stimuli directly unless obtained from the authors), and skilled natives react oppositely to adult L2 learners.
- **OSMAN UN Corpus ([El-Haj & Rayson, LREC 2016](https://aclanthology.org/L16-1038/) `[200]`, [`github.com/drelhaj/OsmanReadability`](https://github.com/drelhaj/OsmanReadability) `[200]`):**
  - **What it contains:** 73,000 parallel UN sentences and documents (`AR.zip`/`AR_docs.zip` undiacritized, `ART.zip`/`ART_docs.zip` auto-diacritized with Mishkal, plus parallel `EN`).
  - **Licence:** No `LICENSE` file in the GitHub repo.
  - **Why it falls short for fitting:** **No human Arabic difficulty labels** (validated only against English Flesch/Fog on parallel UN English). Useful solely as a stress test to verify our pipeline behaves consistently when Mishkal diacritics are added/stripped.
- **Practical path for tashkeel weights:** Keep the research direction (`+1` for unresolved ambiguity) and calibrate or verify its weight either from your own user ratings or via a small controlled rating check on 30–50 SAMER/GLOSS passages rendered unvoweled vs auto-diacritized (or privately purchased Lingualism voweled/unvoweled story pairs).

### 3.2 Dialect decoupled from children's songs (and MSA with dialect dialogue)
- **ReadMe++ Arabic (`User Reviews` 200 + `Social Media` 41):** Verified directly in `readme_ar_*.xlsx` that adult Egyptian/Levantine/Gulf book reviews (e.g., discussing dialects and slang in modern novels) and tweets receive CEFR ratings **3–4 (`B1`–`B2`)**, directly countering BAREC's children's-song distortion (`Spacetoon Songs` mean `8.5`).
- **DLIFLC GLOSS:** Holds **1,095 dialect lessons** (Egyptian, Levantine, Iraqi, Yemeni, Sudanese, Gulf) alongside 488 MSA lessons on the same ILR 1–3+ scale. Catch: 1,090 of the 1,095 dialect lessons are **listening transcripts** rather than reading passages.
- **MSA novels with dialect dialogue:** No open leveled dataset found. (Both SAMER and Khallaf & Sharoff cite Familiar & Assaf's 2017 commercial Georgetown University Press learner edition of *Saaq al-Bambuu*, which is copyrighted and closed.)

---

## 4. Other leveled Arabic corpora, 2024–2026 additions, and BAREC metadata audit

### 4.1 AraEyebility Corpus (2025–2026)
- **Sources & status:** [Gaze4NLP @ LREC 2026 PDF](https://aclanthology.org/2026.gaze4nlp-1.2/) (`[200]`); MDPI *Computation* 2025 ([`10.3390/computation13050108`](https://doi.org/10.3390/computation13050108), `[403]` to scripts, Crossref API `[200]`); **open download on [Harvard Dataverse (`10.7910/DVN/P5WPNS`)](https://doi.org/10.7910/DVN/P5WPNS)** (API `[200]` + zips downloaded cleanly); gated mirror on [HF (`IbtehalSB/AraEyebility_Corpus`)](https://huggingface.co/datasets/IbtehalSB/AraEyebility_Corpus) (`[200]` page, `[401]` files).
- **What it contains (verified directly from `Corpus Texts.zip` and `Text and Gaze Features.zip`):** **587 paragraphs (57,617 words, mean 98.2 words)** drawn from **92 real Arabic books** (many Hindawi titles, e.g., Salama Musa, Ibrahim Mustafa, Ismail Mazhar) across 13 topics: **442 MSA** and **145 Classical Arabic** paragraphs.
- **Labels & raters:** Eye-tracking metrics (fixations, regressions, dwell time) from **15 native Arabic adult speakers** reading silently, plus a 3-class `Readability_Level` (`Easy`: 356, `Medium`: 199, `Difficult`: 32).
- **Vowels & licence:** Measured **6.61% diacritics**; **CC BY-NC 4.0**.
- **How it helps us:** Real book-length-style paragraphs (not short single sentences), real Classical and MSA prose without Quran or children's songs, and objective human gaze effort alongside readability labels.

### 4.2 DARES 1.0 & DARES 2.0 (2024–2025)
- **Sources & status:** [DeTermIt @ LREC-COLING 2024](https://aclanthology.org/2024.determit-1.10/) (`[200]`); ACM TALLIP 2025 ([`10.1145/3770070`](https://dl.acm.org/doi/10.1145/3770070), `[403]` to scripts, Crossref API `[200]`); [`github.com/ArabicNLP-UK/DARES-Readability-Dataset`](https://github.com/ArabicNLP-UK/DARES-Readability-Dataset) (`[200]`, **Apache-2.0**).
- **What it contains (verified directly on `DARES2.0/Annotated_Paper_Dataset.csv`):**
  - **DARES 1.0:** 13,335 Saudi Grade 1–12 textbook items (note Alzubi & Reynolds 2026 found 19.37% duplicate segments).
  - **DARES 2.0:** **13,870 passages** (`train` 9,703, `validation` 1,380, `test` 2,787), mean **70.6 words** (concept-centred passages). Labels: **12 school grades** (`G1`–`G12`) and **4 coarse tiers** (`EE` 721, `UE` 1,578, `INT` 3,285, `HS` 8,286 — heavily skewed to High School, with `G10` alone having 5,203 rows), plus `Annot1`–`Annot3`.
- **Vowels & variety:** **0.00% diacritics** (stripped), MSA school textbooks.
- **How it helps us:** Large `Apache-2.0` unvoweled MSA passage set free of Quran/poetry/song confounds, though skewed toward Saudi Grades 10–12 L1 curricula.

### 4.3 Other textbook/older corpora checked (mostly closed or unlabelled)

| Dataset | Paper & status | Contents & scale | Access & why it does not replace BAREC |
|---|---|---|---|
| **JSTC** (Alzubi & Reynolds, BEA 2026) | [2026.bea-1.52](https://aclanthology.org/2026.bea-1.52/) `[200]` | 82,512 dediacritized segments from 240 Jordanian textbooks (Grades 1–12) | **Private repo due to copyright.** Useful insight: CAMeLBERT QWK collapsed `0.830 -> 0.085` cross-domain onto BAREC while handcrafted features stayed highest (`0.240`). |
| **MoSAR** (Nassiri et al., BDIOT 2019) | [10.1145/3372938.3372961](https://doi.org/10.1145/3372938.3372961) (`[403]`, Crossref `[200]`) | Moroccan primary school textbooks, Grades 1–6 + level 0, L1 MSA | **Not publicly downloadable.** |
| **Al-Khalifa & Al-Ajlan (2010)** / Al-Ajlan et al. (2008) | Crossref [10.1109/icdim.2008.4746711](https://api.crossref.org/works/10.1109/icdim.2008.4746711) `[200]`; 2010 paper cited in BAREC LAW 2025 | 150 Saudi textbook documents, 3 levels | **Not openly hosted.** |
| **AARI** (Al-Tamimi et al. 2014) | Noted in `difficulty-dimensions.md` (`503` server) | Jordanian school textbooks | **Not openly hosted.** |
| **OSMAN** (El-Haj & Rayson, LREC 2016) | [L16-1038](https://aclanthology.org/L16-1038/) `[200]`; [GitHub](https://github.com/drelhaj/OsmanReadability) `[200]` | 73,000 parallel UN sentences & documents (`AR`, `ART`, `EN`) | **No human Arabic readability labels** (evaluated only against English formulas). |

### 4.4 New 2025–2026 BAREC ecosystem additions (all `CC BY-SA 4.0`, hub [`barec.camel-lab.com`](https://barec.camel-lab.com/) `[200]`)
- **BAREC-10M** ([LREC 2026](https://aclanthology.org/2026.lrec-1.921/) `[200]`; [HF](https://huggingface.co/datasets/CAMeL-Lab/BAREC-10M) `[200]`): Scales BAREC to **10M words / 20,535 documents / 45 sub-corpora** (including news, SAMER, full ReadMe++, children's texts, ArabicMMLU, MedArabiQ, Arab Poem CD, 1001 Nights). `Metadata.xlsx` carries `Document`, `Source`, `Book`, `Author`, `Domain`, `Readership Level`, `Text Category`, `Split`, `In BAREC Corpus?`. **Key caveat:** only documents with `In BAREC Corpus? == Yes` have human sentence labels; all new documents' `sents_RL` are **automatically predicted** (useful for vocabulary/length anchoring, not as independent human targets).
- **BAREC-X** ([AACL-IJCNLP 2026](https://aclanthology.org/2026.aacl-long.156/) `[200]`; [HF](https://huggingface.co/datasets/CAMeL-Lab/BAREC-X) `[200]`): **1,793 BAREC sentences** annotated by 3 Arabic educators with **linguistic reasons** for their 1–19 level across 6 categories (`spelling`, `word count`, `morphology`, `syntax`, `vocabulary`, `content`). Useful to audit which features genuinely explain human ratings vs length alone.
- **BAREC-LexBench & BAREC-LexRank** ([EMNLP 2026](https://aclanthology.org/2026.emnlp-main.2314/) `[200]`; [LexBench HF](https://huggingface.co/datasets/CAMeL-Lab/BAREC-LexBench) `[200]` page / `[401]` gated; [LexRank HF](https://huggingface.co/datasets/CAMeL-Lab/BAREC-LexRank) `[200]` page / `[401]` gated): **36,000 pairwise educator comparisons** on open-class Arabic lemmas -> continuous ranked readability lexicon (`BAREC-LexRank`, `BAREC-LexSAMER`, `BAREC-LexComplete`). Directly addresses our weak `wordfreq` `n95` measure.
- **BAREC-TB** ([ArabicNLP 2026](https://aclanthology.org/2026.arabicnlp-main.9/) `[200]`; [HF](https://huggingface.co/datasets/CAMeL-Lab/BAREC-TB) `[200]` page / `[401]` gated): 156K-word CATiB dependency treebank for Arabic children's texts.
- **BAREC-ST-2026** ([ArabicNLP 2026](https://aclanthology.org/2026.arabicnlp-sharedtasks.16/) `[200]`; [HF doc](https://huggingface.co/datasets/CAMeL-Lab/BAREC-Shared-Task-2026-doc) `[200]`): Document-level shared task (same max-sentence doc label limitation already noted in [`doc/calibration.md`](../calibration.md)).

### 4.5 BAREC v1.0 metadata audit and effect of dropping outliers

Inspected local `data/calibration/barec-{train,dev,test}.parquet` ([`CAMeL-Lab/BAREC-Corpus-v1.0`](https://huggingface.co/datasets/CAMeL-Lab/BAREC-Corpus-v1.0) `[200]`, `CC BY-SA 4.0`, [ACL 2025](https://aclanthology.org/2025.findings-acl.842/) `[200]`, [LAW 2025](https://aclanthology.org/2025.law-1.30/) `[200]`): **69,441 sentences**, **1,922 documents**.

**Available metadata columns (20 total):**
- Sentence & analysis: `ID`, `Sentence`, `Word_Count`, `Word`, `Lex`, `D3Tok`, `D3Lex`
- Targets & annotator: `Readability_Level`, `Readability_Level_19`, `Readability_Level_7`, `Readability_Level_5`, `Readability_Level_3`, `Annotator`
- Document-level metadata: `Document` (filename, e.g. `BAREC_Curriculum_01_arb_t1_u01_001.txt`), `Source` (30 values), `Book` (book/grade/edition name, e.g. 263 unique Hindawi titles, 62 Kalima books, 58 Green Library books, 35 Emarati Curriculum textbooks), `Author`, `Domain` (`Arts & Humanities` 1,367 docs; `Social Sciences` 375; `STEM` 180), `Text_Class` (`Advanced` 731; `Foundational` 633; `Specialized` 558), plus `split`.

**Per-source breakdown across all 30 BAREC `Source` values** (counts from full `barec-*.parquet`; cached scorer means from the 1,811 scored docs in `data/calibration/measures-ar-v5.json`):

| Source | Docs (train/dev/test) | Words | Mean lvl (1–19) | Median diac % | Cached `ambig` | Cached `dialect` | Cached `bits` | Cached `sent_len` | Notes for filtering |
|---|---|---:|---:|---:|---:|---:|---:|---:|---|
| `ArabicMMLU` | 344 (284/30/30) | 131,302 | 11.9 | 0.1% | 0.272 | 0.119 | 8.23 | 10.3 | Exam/quiz items (`Book == '#'`) |
| `Majed` | 294 (231/28/35) | 98,680 | 9.2 | 0.6% | 0.365 | 0.038 | 8.77 | 7.6 | Children's magazine |
| `Hindawi` | 275 (226/26/23) | 196,745 | 11.7 | 4.4% (mean 12.5%) | 0.268 | 0.011 | 9.17 | 13.8 | **263 unique `Book` titles** |
| `Wikipedia` | 168 (141/14/13) | 101,387 | 12.7 | 0.9% | 0.333 | 0.013 | 8.09 | 16.2 | 168 articles |
| `Emarati Curriculum` | 126 (91/17/18) | 96,461 | 9.8 | 60.9% | 0.063 | 0.097 | 9.10 | 6.9 | **35 textbooks** (grade in `Book`) |
| `ZAEBUC` | 100 (71/15/14) | 15,361 | 10.7 | 0.0% | 0.343 | 0.001 | 7.32 | 13.4 | Student essays |
| `ReadMe++` | 88 (68/10/10) | 29,802 | 12.4 | 0.5% | 0.342 | 0.008 | 9.19 | 18.9 | Re-annotated ReadMe++ |
| `Hadith` | 75 (68/7/0) | 7,055 | 10.6 | **78.6%** | 0.039 | 0.009 | 5.64 | 9.7 | Heavy tashkeel religious text |
| `WikiNews` | 62 (39/10/13) | 15,939 | 12.2 | **82.5%** | 0.000 | 0.000 | 7.14 | 15.5 | **Auto-diacritized high-lvl news** |
| `Kalima` | 62 (49/5/8) | 37,457 | 11.2 | 0.7% | 0.351 | 0.027 | 9.25 | 12.6 | 62 translated books |
| `Green Library` | 58 (52/2/4) | 35,360 | 10.0 | 1.5% | 0.374 | 0.005 | 8.80 | 10.3 | 58 children's stories |
| `Spacetoon Songs` | 53 (46/3/4) | 3,521 | 8.5 | 0.0% | 0.415 | **0.367** | 9.62 | 4.5 | **Children's songs (dialect spike)** |
| `Quran` | 42 (17/6/19) | 6,934 | 13.2 | **83.4%** | 0.000 | 0.000 | 5.25 | 20.1 | Classical scripture |
| `Arabian Nights` | 24 (17/3/4) | 6,597 | 10.4 | 0.5% | 0.392 | 0.014 | 8.74 | 8.2 | Traditional tales |
| `Old Testament` | 20 (15/3/2) | 7,309 | 12.8 | **81.2%** | 0.000 | 0.060 | 8.40 | 7.8 | Fully voweled translation |
| `BTEC` | 20 (14/3/3) | 14,659 | 8.2 | 0.5% | 0.364 | 0.000 | 9.53 | 5.5 | Travel dialogues |
| `al-Kashkuul` | 17 (17/0/0) | 2,087 | 11.1 | 14.3% | 0.221 | 0.081 | 10.99 | 5.9 | Classical anthology |
| `My Language Sings` | 16 (16/0/0) | 1,491 | 7.8 | 20.8% | 0.157 | **0.278** | 12.35 | 4.0 | Children's songs/poems |
| `Arabic Learner Corpus` | 16 (12/2/2) | 7,491 | 10.3 | 0.8% | 0.387 | 0.000 | 8.66 | 11.0 | Learner-written essays |
| `New Testament` | 16 (10/4/2) | 7,646 | 12.6 | **81.6%** | 0.000 | 0.026 | 7.62 | 7.4 | Fully voweled translation |
| `Constitutions` | 16 (14/1/1) | 27,608 | 13.2 | 0.4% | 0.348 | 0.102 | 6.90 | 16.1 | Legal texts |
| `Subtitles` | 11 (11/0/0) | 3,204 | 8.8 | 0.0% | 0.384 | 0.000 | 10.29 | 5.3 | Movie subtitles |
| `Hanging Odes` | 10 (6/2/2) | 7,219 | **16.3** | 42.5% | 0.050 | 0.026 | 13.72 | 9.2 | Pre-Islamic poetry |
| `chatGPT` | 3 (1/1/1) | 2,059 | 6.0 | 0.4% | 0.418 | **0.283** | 9.61 | 5.2 | Synthetic easy stories |
| 6 single-doc sources (`Hayy ibn Yaqdhan`, `Sara`, `Mama Makes Bread`, `Poems of Suleiman Al-Issa`, `Poems and News`, `UDHR`) | 1 each | 309–1,128 | 6.1–11.8 | 0.8%–31.4% | 0.215–0.336 | 0.000–0.354 | 5.00–12.09 | 2.7–14.4 | `Poems...` / `Poems and News` are songs/verse |

**What happens when we drop outliers from BAREC?** Using cached `data/calibration/measures-ar-v5.json` (read-only check):

| Subset | Docs (`n`) | `sentence_len` ρ | `depth` ρ | `n95` ρ | `bplural` ρ | `ambig` ρ | `bits` ρ | `dialect` ρ | `conn` ρ |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **All BAREC** | 1,811 | +0.711 | +0.665 | +0.050 | +0.148 | **−0.226** | **−0.265** | **−0.140** | −0.001 |
| **Drop Quran + Poetry + Songs** (`Quran`, `Hanging Odes`, `Spacetoon Songs`, `My Language Sings`, `Poems of Suleiman Al-Issa`, `Poems and News`) | 1,726 | +0.698 | +0.652 | +0.035 | +0.191 | **−0.192** | **−0.247** | **−0.097** | −0.051 |
| **Also drop Hadith + OT + NT + WikiNews** (the remaining ~80%-voweled non-curriculum sources) | 1,599 | +0.730 | +0.684 | +0.037 | +0.199 | **−0.147** | **−0.249** | **−0.091** | −0.071 |

**Key takeaway:** Filtering out Quran, poetry, songs, scripture, and WikiNews trims the worst `ambig` and `dialect` distortions and lifts `bplural` and `conn`, **but does not flip `ambig`, `bits`, or `dialect` into positive predictors**. In the remaining 1,599 documents, easy children's magazines (`Majed`, `Green Library`, `BTEC`) are unvoweled (`ambig` 0.36–0.37) while `Emarati Curriculum` is voweled (`ambig` 0.06), and short conversational texts still surprise the news LM more than long formal prose (`Constitutions` `bits` 6.9 vs `Subtitles` 10.3). **Dropping outliers from BAREC helps clean a refit, but cannot replace outside calibration/validation data.**

---

## 5. Link verification log

- **Loaded `200 OK`:** `aclanthology.org/2024.lrec-main.1398/`, `2024.arabicnlp-1.5/`, `2020.lrec-1.373/`, `2024.emnlp-main.682/`, `2025.emnlp-main.491/`, `2025.findings-acl.842/`, `2025.law-1.30/`, `2024.determit-1.10/`, `2021.wanlp-1.11/`, `W18-3703/`, `L18-1366/`, `L16-1038/`, `2022.lrec-1.9/`, `2026.bea-1.52/`, `2026.gaze4nlp-1.2/`, `2026.lrec-1.921/`, `2026.aacl-long.156/`, `2026.emnlp-main.2314/`, `2026.arabicnlp-main.9/`, `2026.arabicnlp-sharedtasks.16/`, `arxiv.org/abs/2305.14463`, `2404.18615`, `2407.03032`, `2502.13520`, `2506.01419`, `barec.camel-lab.com/`, `sites.google.com/nyu.edu/samer`, `camel.abudhabi.nyu.edu/samer-simplification-corpus/`, `camel.abudhabi.nyu.edu/samer-readability-lexicon/`, `github.com/CAMeL-Lab/samer-arabic-readability`, `github.com/tareknaous/readme`, `github.com/Nouran-Khallaf/Arabic-Readability-Corpus`, `github.com/ArabicNLP-UK/DARES-Readability-Dataset`, `github.com/drelhaj/OsmanReadability`, `github.com/global-asp/storybooks-arabic`, `github.com/UniversalCEFR`, `huggingface.co/datasets/CAMeL-Lab/BAREC-Corpus-v1.0`, `BAREC-10M`, `BAREC-X`, `BAREC-Shared-Task-2026-doc`, `UniversalCEFR/readme_ar`, `UniversalCEFR/zaebuc_ar`, `mohres/The_Arabic_E-Book_Corpus`, `alielfilali01/Hindawi-Books-dataset`, `nomeda-lab/hindawi-arabic-sections`, `dataverse.harvard.edu` (`doi:10.7910/DVN/P5WPNS` API + zips), `osf.io/fs3y4/`, `journals.plos.org/plosone/article?id=10.1371/journal.pone.0259987`, `gloss.dliflc.edu/`, `storyweaver.org.in/en/stories?language=Arabic`, `global-asp.github.io/storybooks-arabic/`, `globalstorybooks.net/`, `digitallibrary.io/`, `bloomlibrary.org/language:ar`, `safahat.org/books/categories/children.stories/`, `hindawi.org/en`, `openiti.org/`, `hanadataha.com/groundbreaking/lveling-system/`, `arabthought.org/`, `miqyasaldhad.com/en/text-analyzer`, `miqyasaldhad.com/legals/termsOfUse.en.pdf`, `kutubee.com/`, `3asafeer.com/index.php?page=books`, `nahlawanahil.com/en`, `welovereading.org/`, `lingualism.com/`, `free.ireadarabic.com/ar/`, `arabiclearnercorpus.com/`, `sites.google.com/view/zaebuc/home`, `ksaa.gov.sa/`, `api.crossref.org/works/10.1109/icdim.2008.4746711`.
- **HF gated (`200` card page, `401` on raw files without HF login):** `IbtehalSB/AraEyebility_Corpus`, `CAMeL-Lab/BAREC-LexBench`, `CAMeL-Lab/BAREC-LexRank`, `CAMeL-Lab/BAREC-TB`.
- **Publisher bot-block to scripts (`403`, verified via Crossref API `[200]`):** `doi.org/10.3390/computation13050108`, `dl.acm.org/doi/10.1145/3770070`, `doi.org/10.1145/3372938.3372961`. (`doi.org/10.2458/cms.6483` loaded an anti-bot HTML page.)
- **Failed / blocked / dead:** `ireadarabic.com/` (`403`), `lingualism.com/collections/arabic` (`429`), `miqyasaldhad.com/en/find-a-book` (`404`), `arabthought.org/en/arabi21` (`404`), `camel.abudhabi.nyu.edu/samer/` (`404`), `snd.se/...` & `researchdata.se/...` (`404`), `samer.camel-lab.com/` (ISP redirect), `api.bloomlibrary.org/v1/books?lang=ar` (`401`), `api.digitallibrary.io` (DNS error), `learning.aljazeera.net/en` (DNS error), `hamza.ksaa.gov.sa` (DNS error), `hindawi.org/copyright/` & `safahat.org/copyright/` (timeout).

---

## Most useful for us

1. **SAMER 15-Novel Simplification Corpus + SAMER Lexicon (`BAREC-LexRank` as a bonus):** Gives 15 matched ~10K-word Hindawi novel triples (`Original > Level 4 > Level 3`) for a true whole-book test where syntax/punctuation barely shifts, plus 26K–40K human-leveled lemmas to replace `wordfreq`.
2. **DLIFLC GLOSS (+ Khallaf & Sharoff `Gloss_corpus.csv`):** The only large adult-L2 reading corpus (264 MSA lessons + 1,095 dialect listening transcripts on ILR 1–3+), separating adult-learner difficulty from native children's school grades.
3. **AraEyebility Corpus (Harvard Dataverse, `CC BY-NC 4.0`):** 587 real book paragraphs (92 MSA and Classical books, no Quran or songs) with 15-reader eye-tracking effort and Easy/Medium/Difficult labels, openly downloadable without a gate.
4. **ReadMe++ Arabic (`tareknaous/readme`, `CC BY-NC-SA 4.0`):** 1,945 unvoweled (0.6%) multi-domain sentences/paragraphs on CEFR 1–6 where adult dialect reviews and tweets sit at B1–B2 instead of children's songs.
5. **Hindawi/Safahat full books (`mohres/The_Arabic_E-Book_Corpus`, `CC BY 4.0`) + StoryWeaver/Global Storybooks:** Lets us score complete book files against BAREC's 263 Hindawi book labels at the adult end and 578 open voweled children's books (`L1`–`L5`) at the easy end, since filtering BAREC alone does not un-flip tashkeel, surprise, or dialect.
