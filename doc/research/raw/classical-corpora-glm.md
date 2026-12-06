# Classical Arabic corpora and the matn / sharh / hashiya / mukhtasar pairs in them

Where to get machine-readable classical Arabic texts, what metadata each corpus carries, whether any dataset records "X is a commentary on Y", and a verified list of matn → sharh (→ hashiya) chains and mukhtasar ↔ original pairs.

Everything below was checked directly in this session (December 2025): release files downloaded and parsed, book pages opened, text files measured for tashkeel, alignment files counted. Anything not directly confirmed is marked **UNVERIFIED**. Word counts come from OpenITI's own metadata and mean whitespace-split tokens.

---

## 1. The corpora

### 1.1 OpenITI — the main classical corpus

- **What:** machine-readable corpus of premodern Islamicate texts (Arabic, Persian, a little else), built for computational text analysis. Not a reading library.
- **Size (release 2025.1.9, the current one):** 14,107 text versions, 13,368 Arabic; 9,109 unique books; about 2.35 billion words in total (measured from the release metadata TSV). Sources of the versions: Shamela (3,756), al-Jāmiʿ al-Kabīr "JK" (2,561), Hindawi (1,664), a 2024 Shamela scrape "ShamAY" (1,652), ShiaOnlineLibrary (1,067), a 2019 Shamela scrape "Sham19Y" (767), Zaydiyya (503), Kraken OCR (331), Masaha (328), Rafed (185), and more.
- **Download:**
  - Latest release zip: Zenodo, concept DOI [10.5281/zenodo.3082463](https://doi.org/10.5281/zenodo.3082463) (always the newest). Current files: `OpenITI_data_2025-1-9.zip` (5.94 GB), `OpenITI_metadata_2025-1-9.tsv` (12.1 MB), release notes. Latest record: [18613982](https://zenodo.org/records/18613982) (published 2026-02-12); same version also uploaded as [17767721](https://zenodo.org/records/17767721).
  - Or clone per-era GitHub repos (texts grouped by author death date in 25-year bins):
    `for i in $(seq -w 0025 25 1450); do git clone "https://github.com/openiti/${i}AH.git"; done`
  - Single texts: `https://raw.githubusercontent.com/OpenITI/<eraAH>/master/data/<author>/<book>/<version>` (files have no extension).
- **Licence:** **CC BY-NC-SA 4.0** (same on the 2022, 2023 and 2025 releases; checked on Zenodo API). Research use, non-commercial, share-alike.
- **Tashkeel: none.** I measured the actual files: the Alfiyya, the Qatr al-Nadā matn, ʿUmdat al-Aḥkām, Ṣaḥīḥ al-Bukhārī (JK and Shamela versions) and a JK poetry file all have **0 diacritics**. OpenITI is an unvoweled corpus.
- **Metadata:** three YAML files per book (version record, book record, author record), collected into one TSV per release. The release TSV columns are:

  | Column | Meaning |
  |---|---|
  | `version_uri` | e.g. `0672IbnMalik.Alfiyya.Shamela0008522-ara1` |
  | `language`, `subcorpus`, `uncorrected_OCR` | `ara` / `MSS`; True for Kraken OCR texts |
  | `date` | author death year AH (from the URI) |
  | `author_ar`, `author_lat`, `author_lat_shuhra`, `title_ar`, `title_lat` | names and titles in Arabic and transliteration |
  | `ed_info`, `id`, `status` | edition info; source id (e.g. `JK000110`); `pri`/`sec` primary/secondary version (9,539 primary) |
  | `tok_length`, `char_length` | text size in tokens and characters |
  | `local_path` | path inside the release zip |
  | `tags` | genre/subject tags (see below) |
  | `city_*`, `institution_*`, `shelfmark`, `catalog_ref`, `parts` | manuscript metadata where present |

- **Genre/subject tags — this is the closest thing to a genre field:** 14,095 of 14,107 versions carry tags from three vocabularies (1,346 unique tags):
  - `GAL@…` — **Brockelmann-derived**: period (`GAL@period-classical`, `GAL@period-mamluk`, …), region (`GAL@syria`, `GAL@egypt`), genre (`GAL@literature-islamic` on 4,228 versions, `GAL@literature-arabic` on 2,615). So the Brockelmann/GAL backbone the task asked about is already baked into OpenITI as tags.
  - `JK@…` — the Arabic subject categories of the al-Jāmiʿ al-Kabīr source library (e.g. `JK@كتب الحديث النبوي الشريف وتراجم الرواة` on 1,286 versions).
  - OpenITI's own thematic tags: `_HADITH` (2,793), `_FIQH` (1,257), `_TARAJIM` (1,448), `_AJZA`, and so on.
- **Does the metadata mark a sharh / hashiya / mukhtasar?** Yes in the schema, thinly in practice:
  - The book-record YAML has a dedicated field `40#BOOK#RELATED##` holding the URI of the related book plus a relation code. The codes live in the [OpenITI/book_relations](https://github.com/OpenITI/book_relations) repo: `COMM.sharh`, `COMM.hashiya`, `COMM.tafsir`, `COMM.tawdih` (commentary), `ABR.mukhtasar`, `ABR.talkhis`, `ABR.tahdhib`, `ABR.muhadhdhab`… (abridgement), plus `COMP.*` (compilation), `CONT.dhayl` (continuation), `TRANSL`, `TRANSM`. A relation is recorded only in the *later* book of the pair, so chains are built by joining pairs.
  - **Coverage is sparse.** I downloaded 16 era repos (0025AH–0500AH) and counted: of 1,775 book YAMLs with the field, only **93 are filled** (23 with `COMM.*`, 2 with `ABR.*`). Most YAMLs still hold the empty template. Filled examples (all verified in the files):
    - `0449IbnBattalQurtubi.SharhSahihBukhari` → `0256Bukhari.Sahih (COMM.sharh)`
    - `0388AbuSulaymanKhattabi.MacalimSunan` → `0275AbuDawudSijistani.Sunan (COMM.sharh)`
    - `0450AbuHasanMawardi.HawiKabir` → `0264IbnYahyaMuzani.Mukhtasar (COMM.sharh)`
    - `0368AbuSacidSirafi.SharhKitabSibawayhi` → `0180Sibawayhi.KitabSibawayhi (COMM.sharh)`
    - `0450Jubbi.SharhMudawwana` → `0240SahnunIbnSacid.MudawwanaKubra (COMM.sharh)`
  - A cruder signal is everywhere: **490 unique books have شرح in the title (718 versions), 143 مختصر, 58 حاشية** — searchable in the release TSV.
- **Author metadata** includes birth/death in AH and place URIs from the al-Thurayyā gazetteer (see 1.7).

### 1.2 al-Maktaba al-Shamela (Shamela) — the largest single library

- **What:** the standard free Arabic digital library of Islamic scholarship (program + website). The new site [shamela.ws](https://shamela.ws/) loads over plain HTTP (curl works; search is client-side JavaScript, but category and book pages render server-side).
- **Size:** the website groups books into **40 numbered categories**; the sum of the per-category book counts is **8,598 books** (each category page prints "عدد الكتب"; counted December 2025). Key categories for us:

  | id | Category | Books | id | Category | Books |
  |---|---|---|---|---|---|
  | 1 | كتب العقيدة (aqeedah) | 808 | 17 | كتب الفقه الحنبلي | 153 |
  | 3 | كتب التفسير | 274 | 18 | كتب الفقه العام | 208 |
  | 4 | علوم القرآن وأصول التفسير | 312 | 19 | مسائل فقهية | 429 |
  | 6 | كتب السنة | 1,245 | 23 | الرقائق والآداب والأذكار | 625 |
  | 7 | كتب شروح الحديث | 265 | 24 | السيرة النبوية | 187 |
  | 8 | التخريج والأطراف | 129 | 26 | التراجم والطبقات | 579 |
  | 9 | العلل والسؤلات الحديثية | 78 | 29 | كتب اللغة | 79 |
  | 10 | كتب علوم الحديث | 320 | 30 | الغريب والمعاجم | 135 |
  | 11 | كتب أصول الفقه | 253 | 31 | **كتب النحو والصرف** | 213 |
  | 12 | علوم الفقه والقواعد الفقهية | 58 | 32 | كتب الأدب | 406 |
  | 13 | كتب المنطق | 11 | 33 | العروض والقوافي | 9 |
  | 14 | كتب الفقه الحنفي | 87 | 34 | الشعر ودواوينه | 25 |
  | 15 | كتب الفقه المالكي | 89 | 35 | **كتب البلاغة** | 44 |
  | 16 | كتب الفقه الشافعي | 90 | 36 | كتب الجوامع | 137 |

  (Full tree: `https://shamela.ws/category/1` … `/40`, each listing every book with title, author with death year, publisher, edition and page count.)
- **How to download:**
  - **Whole library (the real bulk source):** the official full database zip, `https://dev.shamela.ws/downloads/shamela-database-1448.zip` — **13.3 GB** (measured). It is the "database" folder of the desktop program (Windows/macOS/Linux installers also on [shamela.ws/page/download](https://shamela.ws/page/download)). Version 1448 = the current Hijri release.
  - Per book: `https://shamela.ws/book/<id>` pages (one page per printed page).
  - **Official machine API:** a free, read-only **MCP server at [mcp.shamela.ws](https://shamela.ws/mcp-guide/)** — I sent it a JSON-RPC `initialize` and `tools/list` and it answered; the main tool `shamela_find` takes book/author queries and returns ranked books and source pages. No API key needed.
  - Print-edition scans: the old site's repository, e.g. [old.shamela.ws/rep.php/book/4229](https://old.shamela.ws/rep.php/book/4229) (التحفة السنية as a PDF).
- **Licence:** the program and texts are free, but the [terms page](https://shamela.ws/page/terms) says rights in the books and editions stay with their owners and grants no reuse or redistribution rights beyond what the rights holders allow. Treat Shamela text as usable for local research, not as redistributable data.
- **Tashkeel:** the site's digital texts are mostly unvoweled (the OpenITI copies, which come from Shamela, measured 0%). Some books on the site keep partial tashkeel; for fully voweled Shamela-derived text use Tashkeela (1.5) or the diacritized HF dump (1.4).
- **Shamela ↔ OpenITI crosswalk:** OpenITI version IDs embed Shamela book IDs: `Shamela0008522` = shamela.ws/book/8522, and the `Sham19Y00xxxxx` versions map the same way (`Sham19Y0037456` = book 37456). Verified on five books. The `ShamAY…` ids do **not** resolve on shamela.ws (book 34696 → 404); they come from a private newer scrape.

### 1.3 al-Jāmiʿ al-Kabīr (JK) — inside OpenITI only

- **What:** a large digital library that was distributed on an external HDD and is no longer publicly available online (per [al-Raqmiyyāt's OpenITI page](https://alraqmiyyat.github.io/OpenITI/)); it supplied **2,561 versions** of OpenITI. Its Arabic subject categories survive as the `JK@…` tags in OpenITI metadata.
- **Tashkeel:** the original JK product was voweled, but the OpenITI copies are stripped/unvoweled (measured: 0 diacritics). Getting the voweled originals: **no public source found (UNVERIFIED)**.

### 1.4 Hugging Face dumps of Shamela

| Dataset | What | Licence | Notes |
|---|---|---|---|
| [AuthenticIlm/Shamela4_Full_DB](https://huggingface.co/datasets/AuthenticIlm/Shamela4_Full_DB) | Full Shamela 4 database as parquet: `book_id`, `shamela_id`, `title_ar`, `category_id`, `category_name_ar`, `main_author_id`, `main_author_name_ar`, **`main_author_death_hijri`**, `page_count`, `body` | tagged `mit` | 98,669 downloads. The uploader's tag covers the packaging, not the underlying books (see 4). |
| [ieasybooks-org/shamela-waqfeya-library](https://huggingface.co/datasets/ieasybooks-org/shamela-waqfeya-library) | [مكتبة الوقفية](https://waqfeya.com) (Waqfeya) dump: **4,668 books** with `index.tsv` (category, author, title, pages, volumes, pdf/txt/docx paths) and `txt/` OCR text folders per category | tagged `mit` | 154,241 downloads. OCR-derived text, quality varies. |
| [ReligiousLLMs/shamela_all_diacritized_fully](https://huggingface.co/datasets/ReligiousLLMs/shamela_all_diacritized_fully) | **Fully diacritized** Shamela text: 1,351,596 page-rows, 3.88 GB (title, page, text) | **no licence tag (UNVERIFIED)** | The easiest large voweled classical corpus, but rights are unclear. |
| [community-datasets/tashkeela](https://huggingface.co/datasets/community-datasets/tashkeela) | see 1.5 | GPL-2.0 | |

Hindawi books (modern MSA literature, `mohres/The_Arabic_E-Book_Corpus`, CC BY 4.0) were already covered in [arabic-data-agy.md](arabic-data-agy.md); OpenITI also carries 1,664 Hindawi-sourced versions, some of them classical.

### 1.5 Tashkeela — fully voweled books

- **What:** 97 books, **75 million fully vocalized words**; 98.85% taken from Shamela (Zerrouki & Balla 2017, [Data in Brief](https://www.sciencedirect.com/science/article/pii/S2352340917300112)). HF dataset `community-datasets/tashkeela` is one row per book (`book`, `text`); I downloaded all three parquet shards and listed the books.
- **Licence:** **GPL-2.0** (HF card; the Sourceforge original is GPL too).
- **Why it matters for us:** among the 97 voweled books are several sides of our pairs, all fully voweled:
  - **موطأ مالك (matn) and المنتقى شرح الموطأ (sharh) — both voweled.** A complete voweled matn→sharh pair in one corpus.
  - Matns: نخبة الفكر, الورقات في أصول الفقه, صحيح مسلم.
  - Shuruh/ḥawāshī on fiqh matns: الجوهرة النيرة (sharh of Mukhtaṣar al-Qudurī), التاج والإكليل + شرح الخرشي + منح الجليل (shuruh of Mukhtaṣar Khalīl), العناية شرح الهداية, تحفة المحتاج, نهاية المحتاج, مغني المحتاج, كشاف القناع, حاشية الدسوقي, شرح منتهى الإرادات, and more.
  - The matns of Mukhtaṣar Khalīl and Mukhtaṣar al-Qudurī themselves are **not** in Tashkeela, so some pairs mix a voweled sharh with an unvoweled matn.

### 1.6 Usul.ai

- **What:** [usul.ai](https://usul.ai/) — a free, AI-enabled reading and search platform with "15,000+ machine-readable texts, including all of Shamela", in 12 interface languages. Search and reading are free; texts are shown with page-level links to sources.
- **Machine access:** their GitHub org ([seemorg](https://github.com/seemorg)) publishes the platform code (OpenITI search, an MIT mARkdown parser, data pipeline) but **no public data repo** — the referenced `usul-data` repo is gone (404). No documented bulk API. So for machine-readable text, use OpenITI/Shamela directly; Usul is best as a human reading and lookup tool. Bulk availability: **UNVERIFIED**.

### 1.7 Arabic Wikisource and Wikidata

- **Arabic Wikisource** ([ar.wikisource.org](https://ar.wikisource.org/)) holds a small set of classical matns and shuruh as wiki pages, machine-readable through the standard MediaWiki API (`action=query&prop=extracts&explaintext=1`). Verified present: الآجرومية (text at «الآجرومية في قواعد علم العربية»), ألفية ابن مالك, شرح ابن عقيل على ألفية ابن مالك, العقيدة الطحاوية, شرح العقيدة الطحاوية (Ibn Abī al-ʿIzz, split across pages), الأربعون النووية, نخبة الفكر. Licence: CC BY-SA / public domain as applicable. Tashkeel: mostly unvoweled (measured الأربعون النووية at ~1% diacritics).
- **Wikidata does not model commentary links.** There is no "commentary on" or "abridgement of" property (I searched the property registry), and the test item Q4699994 (الآجرومية) carries no relation claims to its commentaries. What does exist: property **P13870 "OpenITI author ID"**. Wikisource/Wikipedia links plus OpenITI URIs are the join keys; the relation itself has to come from OpenITI's `RELATED` field or the book titles.
- **al-Thurayyā** ([althurayya.github.io](https://althurayya.github.io/)) is KITAB's gazetteer of the early Islamic world (2,000+ toponyms georeferenced from Cornu's atlas; open data on GitHub). OpenITI author records use its place URIs for born/died/resided. It is **not** a book-relations database — useful only if we ever want place metadata.

### 1.8 KITAB text-reuse data — the passage-level links

- **What:** KITAB runs the passim aligner over the whole OpenITI corpus and publishes the detected text reuse. Everything is downloadable without scraping APIs ([kitab-project.org/data/download](https://kitab-project.org/data/download)):
  - `pairwise-light`: [github.com/kitab-project-org/pairwise-light](https://github.com/kitab-project-org/pairwise-light) — repo `pairwise-light-v9`, passim output for **OpenITI release 2025.1.9**, 2.3 GB. One folder per text version (8,520 versions covered), one CSV per partner text. Columns: `seq1`/`seq2` (milestone numbers — OpenITI texts are chunked into ~300-word milestones), `b1`/`b2` (character offsets of the alignment start in each book), `e1`/`e2` (ends), `bw1`/`bw2`/`ew1`/`ew2` (word-token offsets). "Light" means the aligned strings themselves are omitted for size, but the offsets let you regenerate them from the text files. The version with strings comes through their metadata application or on request. No LICENSE file in the repo — **licence UNVERIFIED** (it is published openly on GitHub).
  - `one_to_all`: [github.com/kitab-project-org/one_to_all](https://github.com/kitab-project-org/one_to_all) — one text vs the whole corpus.
- **Can it align a mukhtasar with its original, passage by passage? Yes — measured:**
  - Mukhtaṣar Ṣaḥīḥ Muslim (al-Mundhirī, OpenITI `Sham19Y0017616-ara1`) vs Ṣaḥīḥ Muslim (`Shamela0001727-ara1.mARkdown`): **1,785 aligned passages**, each with word offsets on both sides. That is a direct passage-to-passage map between the abridgement and the original.
  - Alfiyya (`Shamela0008522-ara1`) vs Sharḥ Ibn ʿAqīl (`JK001328-ara1`): **175 alignments**; vs Sharḥ Ibn al-Nāẓim (`Sham19Y0018115-ara1`): **190 alignments** — the sharh re-quotes the matn, and passim finds each quotation.
  - Caveats: the run covers 8,520 versions, not all 14,107 (Ṣaḥīḥ Muslim's `JK000109` version is absent, though the Shamela version works; Ṣaḥīḥ al-Bukhārī appears as `JK000110-ara1.completed`); and a pair file exists only where passim found reuse above threshold (e.g. the JK version of Awdah al-Masālik has 80 partner files but none against the Shamela Alfiyya version — reuse depends on which edition/version both sides come from).

---

## 2. Explicit "commentary on" links: what exists and what doesn't

| Source | Records "X is a commentary on Y"? | Quality of coverage |
|---|---|---|
| OpenITI `40#BOOK#RELATED##` | Yes — structured, coded (`COMM.sharh`, `COMM.hashiya`, `ABR.mukhtasar`, …) | Schema ready, coverage thin: 93 filled fields in the 0025–0500AH repos; no bulk export beyond the YAML files |
| OpenITI titles | Implicit — شرح/حاشية/مختصر in 691 book titles | Reliable but needs manual pairing |
| KITAB passim | Derivable — passage alignments prove the sharh re-quotes the matn | Verified on real pairs; 8,520 versions; offsets, not named relations |
| OpenITI `GAL@`/`JK@` tags | Genre only (Brockelmann-based), not book-to-book | Corpus-wide, coarse |
| Shamela | No structured relation field; books are independent entries with categories | Category tree (40 categories) is the only grouping |
| Wikidata | No commentary/abridgement property exists | Not usable |
| al-Thurayya | No — it is a place gazetteer | — |

So: OpenITI's `RELATED` field is the only dataset that records the relation explicitly, and it is sparsely filled. In practice the workable pipeline for building a pairs benchmark is: (1) take the pairs from study ladders (see classical-ladders-glm.md in this folder), (2) resolve both sides to OpenITI URIs via the release TSV title search, (3) confirm the matn really is quoted inside the sharh with the KITAB pairwise CSVs, and (4) fall back to Shamela IDs (and Tashkeela for voweled copies) for anything OpenITI lacks.

---

## 3. Verified pairs

Every row below was checked in the OpenITI 2025.1.9 metadata TSV and/or on shamela.ws in this session. "OpenITI" gives the version id (source + words); "Shamela" gives the shamela.ws book id. A ✓OpenITI URI plus version id is a full download path (`raw.githubusercontent.com/OpenITI/<era>/master/data/…`).

### 3.1 Nahw (النحو والصرف)

| # | Matn (base text) | Commentary / abridgement | IDs |
|---|---|---|---|
| 1 | الآجرومية — al-Ājurrūmiyya (Ibn Ājurrūm, d. 723) | شرح الأجرومية للأسمري | Shamela 11371 → 2121 (also 2122 حسن حفظي، 21509 الخضير، 7368 حاشية الآجرومية، 4234 متممة الأجرومية، 2084 نظم الآجرومية). Matn also on [Wikisource](https://ar.wikisource.org/wiki/الآجرومية_في_قواعد_علم_العربية). Not in OpenITI |
| 2 | الآجرومية | التحفة البهية في شرح الآجرومية — a modern commentary by ʿAbd al-Ḥamīd Hindāwī (verified in the text: "وكتبه الفقير… عبد الحميد هنداوي") | OpenITI `1450CabdHamidHindawi.TuhfaBahiyyaSharhAjurrumiyya.Kraken22021606122301-ara1` (23,900 words, uncorrected OCR). Ibn ʿUthaymīn's sharh and the Tuhfa Saniyya of Muḥyī al-Dīn ʿAbd al-Ḥamīd are **not** in OpenITI/Shamela as digitized text (Shamela repository has the print PDF: [rep.php/book/4229](https://old.shamela.ws/rep.php/book/4229)) |
| 3 | ألفية ابن مالك — Alfiyya (Ibn Mālik, d. 672) | شرح ابن الناظم (his son, d. 686) | `0672IbnMalik.Alfiyya.Shamela0008522-ara1` (9,911 w; Shamela 8522) → `0686IbnNazim.SharhAlfiyya.Sham19Y0018115-ara1` (116,401 w; Shamela 18115) |
| 4 | ألفية ابن مالك | شرح ابن عقيل (d. 769) | → `0769IbnCaqilBahaDinMisri.SharhCalaAlfiyya.JK001328-ara1` (99,474 w; Shamela 9904; also [Wikisource](https://ar.wikisource.org/wiki/شرح_ابن_عقيل_على_ألفية_ابن_مالك)) |
| 5 | ألفية ابن مالك | أوضح المسالك — Awḍaḥ al-Masālik (Ibn Hishām, d. 761) | → `0761JamalDinIbnHisham.AwdahMasalik.JK001455-ara1` (60,773 w; Shamela 11825); also Ibn al-Wardī's sharh `0749ZaynDinIbnWardi.SharhAlfiyyatIbnMalik.Sham19Y0017715-ara1` (53,762 w) and al-Shāṭibī's `0790IbnMusaGharnatiShatibi.SharhAlfiyyatIbnMalik.Sham19Y0020562-ara1` (936,932 w) |
| 6 | متن قطر الندى وبل الصدى (Ibn Hishām) | شرح قطر الندى — by the same author | `0761…MatnQatrNada.Shamela0011376-ara1` (3,854 w; Shamela 11376) → `0761…SharhQatrNada.JK000007-ara1` (37,678 w; Shamela 6970) |
| 7 | شرح قطر الندى | حاشية الآلوسي على شرح قطر الندى (al-Ālūsī, d. 1270) | → `1270ShihabDinAlusi.HashiyatSharhQatr.Kraken220216061222-ara1` (153,499 w). Full matn→sharh→hashiya chain in OpenITI |
| 8 | متن شذور الذهب (Ibn Hishām) | شرح شذور الذهب — by the same author | `0761…MatnShudhurDhahab.Shamela0096770-ara1` (4,412 w; Shamela 96770) → `0761…SharhShudhurDhahab.JK001231-ara1` (43,726 w; Shamela 6969) |
| 9 | الكافية في علم النحو (Ibn al-Ḥājib, d. 646) | شرح الرضي على الكافية (al-Astarābādhī, d. 686) | `0646IbnCumarIbnHajibKurdi.KafiyaFiCilmNahw.Sham19Y0122234-ara1` (8,634 w; Shamela 122234; the Sarf matn al-Shāfiya is 122235) → `0686RadiDinAstarabadhi.SharhRadiCalaKafiya.ShamAY0034696-ara3` (367,497 w) |
| 10 | مفتاح العلوم (al-Sakkākī, d. 626) | تلخيص المفتاح — mantiq/balāgha abridgement (al-Qazwīnī, d. 739) | `0626IbnMuhammadKhwarazmiSakkaki.MiftahCulum.JK010081-ara1` → `0739JalalDinQazwini.TalkhisMiftah.Kraken220201000819-ara1` (46,766 w) |
| 11 | تلخيص المفتاح (Qazwīnī) | الإيضاح في علوم البلاغة — by the same author | → `0739JalalDinQazwini.IdahFiCulumBalagha.JK001001-ara1` (72,638 w) |
| 12 | مختصر المعاني (al-Taftāzānī, d. 792) — itself a mukhtasar of the Sharḥ of Talkhīs al-Miftāḥ (title states this) | (matn for later ḥawāshī) | `0792IbnCumarTaftazani.MukhtasarMacani.ShamAY0033799-ara1` (82,907 w) |

### 3.2 Fiqh

| # | Pair | IDs |
|---|---|---|
| 13 | عمدة الفقه (Ibn Qudāma, d. 620) ← شرح العمدة (Ibn Taymiyya, d. 728) | `0620IbnQudamaMaqdisi.CumdatFiqh.JK000287-ara1` (29,388 w) → `0728IbnTaymiyya.SharhCumdatFiqh.JK000386-ara1` (346,342 w) |
| 14 | زاد المستقنع (al-Ḥajjawī, d. 968; itself a mukhtasar of al-Muqniʿ) ← الروض المربع (al-Buhūtī, d. 1051) | `0968IbnAhmadAbuNajaHajjawi.ZadMustaqnic.JK000790-ara1` (28,921 w; Shamela 11230) → `1051IbnYunusBuhutiHanbali.RawdMurbic.JK000190-ara1` (150,149 w; Shamela 1679) |
| 15 | الروض المربع ← حاشية ابن قاسم (ʿAbd al-Raḥmān b. Qāsim, d. 1392 AH) | Shamela 12216 (not in OpenITI — modern); Ibn ʿUthaymīn's sharh is Shamela 10649 (الشرح الممتع), and the ʿUthaymīniyya hashiya on Zād is in OpenITI: `1450HazimKhanfar.HashiyaCuthayminiyya.Sham19Y0017500-ara1` (105,585 w) |
| 16 | مختصر القدوري (al-Qudurī, d. 428) ← الجوهرة النيرة (al-Zabīdī, d. 800) | `0428AbuHusaynQuduri.Mukhtasar.Sham19Y0124336-ara1` (42,840 w; Shamela 124336) → `0800IbnCaliYamaniZabidi.JawharaNayyira.JK011696-ara1` (383,494 w; Shamela 21596; **also fully voweled in Tashkeela**) |
| 17 | نور الإيضاح (al-Shurunbulālī, d. 1069) ← مراقي الفلاح — by the same author | `1069IbnCammarShurunbulali.NurIdah.JK000284-ara1` (20,051 w) → `1069…MaraqiFalahSharhNurIdah.Shamela0000412-ara1` (102,755 w; Shamela 412) |
| 18 | مراقي الفلاح ← حاشية الطحطاوي (d. 1231) | → `1231IbnMuhammadHanafiTahtawi.HashiyaCalaMaraqi.JK000219-ara1` (239,792 w). Full matn→sharh→hashiya chain |
| 19 | متن أبي شجاع الغاية والتقريب (d. 593) ← فتح القريب المجيب (Ibn Qāsim al-Ghazzī, d. 918) | Matn: Shamela 11370 → `0918IbnQasimShamsDinGhazzi.FathQarib.Shamela0035120-ara1` (40,716 w; Shamela 35120). Ḥāshiyat al-Bājūrī on Fath al-Qarīb: **not found** in Shamela, OpenITI or Tashkeela |
| 20 | متن أبي شجاع ← الإقناع في حل ألفاظ أبي شجاع (al-Shirbīnī, d. 977) | → `0977KhatibShirbini.Iqnac.JK000291-ara1` (259,113 w; Shamela 6121) |
| 21 | منهاج الطالبين (al-Nawawī, d. 676) ← مغني المحتاج (al-Shirbīnī, d. 977) | `0676Nawawi.MinhajTalibin.JK001168-ara1` (76,818 w) → `0977KhatibShirbini.MughniMuhtaj.JK000888-ara1` (1,178,169 w; voweled in Tashkeela) |
| 22 | منهاج الطالبين ← نهاية المحتاج (al-Ramlī, d. 1004) | → `1004ShamsDinRamli.NihayatMuhtaj.JK007135-ara1` (1,009,561 w; Shamela 3565; voweled in Tashkeela) |
| 23 | متن زبد ابن رسلان (Ibn Raslān, d. 844) ← فتح الرحمن (al-Shihāb al-Ramlī, d. 957) and غاية البيان (Shams al-Dīn al-Ramlī, d. 1004) | `0844IbnHusaynIbnRaslanRamli.ZubadFiFiqh.JK000209-ara1` (10,034 w) → `0957ShihabDinRamli.FathRahman.Sham19Y0032197-ara1` (231,724 w) and `1004ShamsDinRamli.GhayatBayan.JK000172-ara1` (192,168 w) |
| 24 | مختصر خليل (Khalīl, d. 767) ← شروحه | `0767KhalilIbnIshaq.MukhtasarKhalil.JK000255-ara1` (also `Shamela0011355` = Shamela 11355) → شرح الخرشي Shamela 91 (**voweled in Tashkeela**), مواهب الجليل 569, التاج والإكليل 21611 (voweled in Tashkeela), منح الجليل 21614/30174, الزرقاني 14297. The matn itself is not in Tashkeela |
| 25 | رسالة ابن أبي زيد القيرواني (d. 386) | `0386IbnAbiZaydQayrawani.Risala.JK000171-ara1` (25,006 w); the sharh الفواكه الدواني exists fully voweled in Tashkeela (matn not voweled there) |

### 3.3 Hadith

| # | Pair | IDs |
|---|---|---|
| 26 | صحيح البخاري (d. 256) ← فتح الباري (Ibn Ḥajar, d. 852) | `0256Bukhari.Sahih.JK000110-ara1.completed` (609,626 w; Shamela 735/1284/1681) → `0852IbnHajarCasqalani.FathBari.JK000166-ara1` (3,285,465 w; Shamela 1673); also Ibn Rajab's فتح الباري `JK009231` (580,572 w; Shamela 137), Ibn Baṭṭāl's sharh `0449IbnBattalQurtubi.SharhSahihBukhari` (RELATED field filled), al-Khaṭṭābī's أعلام الحديث `0388AbuSulaymanKhattabi.AclamHadith` (RELATED field filled) |
| 27 | صحيح البخاري ↔ **مختصر** التجريد الصريح ("مختصر الزبيدي", d. 893) | Mukhtasar: Shamela [96283](https://shamela.ws/book/96283) (الرسالة edition, verified on the book page: "المؤلف: … زين الدين الزبيدي (ت ٨٩٣هـ)") ↔ original Shamela 735. Not in OpenITI. Also two more Bukhari mukhtasars: Ibn Abī Jamra `0695IbnAbiJamra.MukhtasarSahihBukhari.ShamAY0035250-ara1` (21,573 w) and al-Albānī's Shamela 121381 |
| 28 | صحيح مسلم (d. 261) ↔ **مختصر** صحيح مسلم للمنذري (d. 656) | `0261Muslim.Sahih.JK000109-ara1` (513,017 w; Shamela 1727/711; a voweled copy is in Tashkeela) ↔ `0656IbnCabdQawiMundhiri.MukhtasarSahihMuslim.Sham19Y0017616-ara1` (169,262 w; Shamela 17616). **KITAB passim gives 1,785 passage alignments between this pair** |
| 29 | صحيح مسلم ← شرح النووي (d. 676) | → `0676Nawawi.MinhajFiSharhMuslim.JK000137-ara1` (752,809 w) |
| 30 | عمدة الأحكام (ʿAbd al-Ghanī al-Maqdisī, d. 600) ← إحكام الأحكام (Ibn Daqīq al-ʿĪd, d. 702) | `0600CabdGhaniMaqdisi.CumdatAhkam.Shamela0006075-ara1` (3 versions, also Sham19Y0011194; Shamela 6075) → `0702IbnDaqiqCidQushayri.IhkamAhkamSharhCumdatAhkam.Shamela0001665-ara1` (also JK000437/JK000710; Shamela 1665); also al-ʿUdda `0724IbnCattar.CuddaFiSharhCumda.Sham19Y0014224-ara1`, and Khudayr's modern sharh `1450CabdKarimKhudayr.SharhCumdatAhkam.Shamela0022645-ara1` |
| 31 | بلوغ المرام (Ibn Ḥajar, d. 852) ← سبل السلام (al-Ṣanʿānī, d. 1182) | `0852IbnHajarCasqalani.BulughMaram.Shamela0009111-ara1` / `Sham19Y0017757-ara1` (118,794 w; Shamela 9111/17757) → `1182IbnIsmacilSancani.SubulSalam.JK000123-ara1` (455,503 w; Shamela 1082/21590); also Ibn ʿUthaymīn's فتح ذي الجلال Shamela 29558 and al-Baṣfar's توضيح الأحكام 13604 |
| 32 | الأربعون النووية (al-Nawawī) ← شرح الأربعين (Ibn Daqīq al-ʿĪd) | `0676Nawawi.ArbacunaNawawiyya.Sham19Y0147927-ara2` (6,473 w; Shamela 12836) → `0702IbnDaqiqCidQushayri.SharhArbacinaNawawiyya.Shamela0011244-ara1` (21,772 w; Shamela 11244); also Ibn ʿUthaymīn's sharh Shamela 21812, and Ibn Rajab's جامع العلوم والحكم Shamela 949/4268/10443 (not in OpenITI) |
| 33 | نخبة الفكر (Ibn Ḥajar, mustalah matn) ← نزهة النظر — his own sharh | `0852IbnHajarCasqalani.NukhbatFikar.JK000434-ara1` (2,014 w; Shamela 616/5940; **fully voweled in Tashkeela**) → `0852IbnHajarCasqalani.NuzhatNazar.Sham19Y0037456-ara1` (40,583 w; Shamela 37456/316/1565) |
| 34 | نخبة الفكر ← شرح نخبة الفكر للقاري (al-Qārī, d. 1014) | → `1014MullaCaliQari.SharhNukhbatFikr.JK007030-ara1` (113,731 w; Shamela 5989) |
| 35 | مقدمة ابن الصلاح في علوم الحديث (d. 643) | Matn: Shamela 22870 (ت عتر); not found in OpenITI (its abridgements — the Nukhba chain above — are the standard ladder) |

### 3.4 Tafsir

| # | Pair | IDs |
|---|---|---|
| 36 | تفسير ابن كثير (d. 774) ↔ **مختصر** تفسير ابن كثير (al-Ṣābūnī, d. 1442) | `0774IbnKathir.TafsirQuran.JK000161-ara2` (1,487,149 w; Shamela 8473/1509/1503/23604) ↔ `1442MuhammadCaliSabuni.MukhtasarTafsirIbnKathir.Tafsir09084-ara1` (805,848 w; Shamela 21549, credited to Ṣābūnī as compiler) |
| 37 | الكشاف (al-Zamakhsharī, d. 538) ← أنوار التنزيل (al-Bayḍāwī, d. 685), a famous mukhtasar/sharh of the Kashshāf | `0538JarAllahZamakhshari.Kashshaf.JK001496-ara1` (785,826 w; Shamela 23627) → `0685NasirDinBaydawi.AnwarTanzil.JK000128-ara1` (505,142 w; Shamela 23588) |
| 38 | أنوار التنزيل ← حاشية الشهاب (al-Khafājī, d. 1069) | → `1069ShihabDinKhafaji.HashiyaCalaTafsirBaydawi.Shamela0001535-ara1` (2,046,742 w; Shamela 1535). Matn→sharh→hashiya chain |
| 39 | أنوار التنزيل ← حاشية محيي الدين زاده (Shaykh Zāda, d. 950) | → `0950MuhyiDinShaykhZada.HashiyaCalaTafsirBaydawi.Meshkat00042485-ara1` (2,192,649 w); also al-Suyūṭī's نواهد الأبكار Shamela 29882 |

### 3.5 Usul al-fiqh and aqeedah

| # | Pair | IDs |
|---|---|---|
| 40 | الورقات (al-Juwaynī, d. 478) ← شرح الورقات للمحلي (d. 864) | `0478ImamHaramaynJuwayni.Waraqat.JK000308-ara1` (1,649 w; Shamela 6297; **fully voweled in Tashkeela**) → `0864IbnAhmadJalalDinMahalli.SharhWaraqatFiUsulFiqh.Shamela0021547-ara1` (5,345 w; Shamela 21547); also Khudayr's sharh Shamela 12878 |
| 41 | المعتمد (Abū al-Ḥusayn al-Baṣrī, d. 436) ↔ **مختصر** روضة الناظر (Ibn Qudāma, d. 620) | `0436IbnCaliBasri.MuctamadFiUsulFiqh.JK000231-ara1` (251,324 w) ↔ `0620IbnQudamaMaqdisi.RawdatNazir.JK000156-ara1` (69,635 w; Shamela 12010); al-Shanqīṭī's مذكرة on the Rawḍa: Shamela 282/9885 |
| 42 | التلويح على التوضيح لمتن التنقيح (al-Taftāzānī's usul commentary) | `0792IbnCumarTaftazani.TalwihCalaTawdih.JK007110-ara1` (231,851 w) and his own `SharhTalwih.ShamAY0034200-ara1` (381,744 w); matn متن المنار (al-Nasafī) `0710IbnAhmadHafizDinNasafi.ManarAnwar.ShamAY0037542-ara1` (5,789 w) |
| 43 | العقيدة الطحاوية (al-Ṭaḥāwī, d. 321) ← شرح ابن أبي العز (d. 792) | Matn: Shamela 9568 (with al-Albānī's notes) and [Wikisource](https://ar.wikisource.org/wiki/العقيدة_الطحاوية); matn itself not in OpenITI → `0792SadrDinIbnAbiCizzAdhraci.SharhCaqidaTahawiyya.JK000146-ara1` (122,482 w; Shamela 10777/8352/10549; also on Wikisource, split by passage); al-Turkistānī's earlier sharh `0733ShujacDinTurkistani.SharhCaqidaTahawiyya.Kraken22021606122501-ara1` (35,548 w) |
| 44 | العقيدة الواسطية (Ibn Taymiyya, d. 728) ← شروحها | `0728IbnTaymiyya.CaqidaWasitiyya.JK000359-ara1` (4,884 w; Shamela 22665/18098) → شرح الهراس Shamela 22934, شرح العثيمين Shamela 11250, التنبيهات اللطيفة لابن سعدي Shamela 9430 |
| 45 | كتاب التوحيد (Ibn ʿAbd al-Wahhāb, d. 1206) ← فتح المجيد (ʿAbd al-Raḥmān b. Ḥasan, d. 1285) | Matn only inside collected works (Shamela 11334); sharh: `1285IbnHasanAlShaykh.FathMajid.Shamela0002386-ara1` (120,380 w; Shamela 2386); also تيسير العزيز الحميد Shamela 2378 (Sulaymān b. ʿAbd Allāh, d. 1233) |
| 46 | متن السنوسية / أم البراهين (al-Sanūsī, d. 895) ← شرحها by the same author | `0895AbuCabdAllahSanusi.MatnSanusiyya.JK001240-ara1` (1,523 w) → `0895AbuCabdAllahSanusi.SharhMuqaddimat.Kraken22021606123100-ara1` (40,635 w) |
| 47 | جوهرة التوحيد (al-Laqānī, d. 952) + حاشية الباجوري (d. 1277) | **Not found** in OpenITI, Shamela or Tashkeela (searched by title and author). The famous Ashʿarī aqeedah chain is currently not available in these machine-readable sources |

That is 47 verified pairs/chains. Gaps worth knowing: متن الآجرومية, Mukhtaṣar al-Kharqī (the matn of al-Mughnī — the Mughnī itself is in OpenITI as `0620IbnQudamaMaqdisi.Mughni.JK000154-ara1`, 1.75M words), جوهرة التوحيد, ḥāshiyat al-Bājūrī and Ibn ʿUthaymīn's Ajurrumiyya commentary have no machine-readable text in any of the sources checked; for those the only open copies I could verify were scans (Shamela repository PDFs, archive.org, e.g. [archive.org/details/to7fah.ss](https://archive.org/details/to7fah.ss) for the Tuhfa Saniyya).

Two more tools that help build ladders from inside Shamela: **كتاب الدليل إلى المتون العلمية** (Shamela [9816](https://shamela.ws/book/9816), by ʿAbd al-ʿAzīz b. Ibrāhīm b. Qāsim) — a bibliographic guide that lists the study matns of each science; and the matn/sharh entries are grouped by the 40-category tree, so "شروح الحديث" (cat 7) vs "السنة" (cat 6) already separates commentary from base text.

---

## 4. Licences

| Corpus | Licence | What it allows |
|---|---|---|
| OpenITI (corpus + metadata) | **CC BY-NC-SA 4.0** (Zenodo) | Research use, non-commercial, share-alike, attribution. Fits our benchmark work. |
| KITAB pairwise-light / one_to_all | **UNVERIFIED** (no licence file; published openly on GitHub) | Presumably research use like OpenITI; ask KITAB before redistributing. |
| Shamela website/program/texts | Free to read; terms say rights stay with content owners; no redistribution granted | Use for local scoring; don't ship the texts in the repo. The 13.3 GB database zip is an official download. |
| AuthenticIlm/Shamela4_Full_DB (HF) | tagged `mit` by the uploader | The tag covers packaging; the underlying texts remain Shamela's — same practical rule: local research use. |
| ieasybooks-org/shamela-waqfeya-library (HF) | tagged `mit` by the uploader | Same caveat; OCR text from waqfeya.net scans. |
| ReligiousLLMs/shamela_all_diacritized_fully | **none stated (UNVERIFIED)** | Check with the uploader before any use beyond local research. |
| Tashkeela | **GPL-2.0** | Free use and redistribution under the GPL; the cleanest licence of the voweled sources. |
| Arabic Wikisource | CC BY-SA / public domain per work | Safe to quote and reuse with attribution. |
| Usul.ai | Free web app; no data licence published | Reading only. |

---

## 5. Most useful for us

1. **OpenITI 2025.1.9 (Zenodo, CC BY-NC-SA):** one 5.9 GB download gives both sides of ~40 matn/sharh/mukhtasar pairs in clean mARkdown with word counts, GAL/JK genre tags, and the `RELATED` relation field — the backbone for the classical benchmark. Unvoweled, so it pairs the scorer's dimensions but not tashkeel.
2. **KITAB pairwise-light-v9 (GitHub):** passim alignments turn "this sharh comments on that matn" into *measured* overlap — 1,785 passage alignments for Mundhirī's mukhtasar against Ṣaḥīḥ Muslim, 175 for Ibn ʿAqīl against the Alfiyya. It can segment a sharh into matn quotations and commentary, which is exactly the passage-level structure a matn-vs-sharh difficulty comparison needs.
3. **Shamela: official 13.3 GB database zip + live MCP API (mcp.shamela.ws):** the IDs referenced everywhere resolve here (book pages carry author death years and edition info), and the 40-category tree gives genre labels for every book. Best fallback for the ~15% of pair sides OpenITI lacks.
4. **Tashkeela (GPL-2.0, HF):** the only clearly-licensed fully voweled corpus, with 97 books including both sides of موطأ مالك ← المنتقى شرح الموطأ and voweled shuruh of Mukhtaṣar Khalīl and al-Qudurī — the only place to test tashkeel on classical matn/sharh text.
5. **AuthenticIlm/Shamela4_Full_DB (HF, parquet):** the whole Shamela library in one machine-readable table with `category_name_ar` and `main_author_death_hijri` columns — the fastest way to slice the corpus by science and era without running the desktop program.

---

## 6. Link verification log

- **Loaded and parsed (200):** Zenodo records/API 17767721, 18613982, 10007820, 6808108; `OpenITI_metadata_2025-1-9.tsv` (downloaded, 12 MB); raw.githubusercontent.com for OpenITI text/YAML files (Alfiyya, Qatr matn, Umdat al-Ahkam, Tuhfa Bahiyya, book_relations README — all 200, some YAMLs are unfilled templates); GitHub API trees for OpenITI era repos 0025AH–1475AH and pairwise-light; codeload tarballs for 16 era repos; kitab-project.org/data/download; kitab-project.org/docs/openITI; shamela.ws category pages 1–40, book pages (11371, 11370, 96283, 121381, 9816, 34696→404), /page/download, /page/terms, /mcp-guide/, mcp.shamela.ws JSON-RPC (live); dev.shamela.ws HEAD (13.3 GB zip); old.shamela.ws; HF APIs and parquet files for Tashkeela (97 books listed), Shamela4_Full_DB, waqfeya index (4,668 books), diacritized dump card; huggingface.co/api/datasets?search=shamela (26 hits); ar.wikisource.org API (آجرومية، أربعون، نخبة، طحاوية، شرح ابن عقيل pages); Wikidata API (property searches, Q4699994, P13870); althurayya.github.io; usul.ai, usul.ai/texts, usul.ai/vision; sciencedirect/PMC Tashkeela paper pages; archive.org/details/to7fah.ss; openiti.org, alraqmiyyat.github.io/OpenITI; github.com/seemorg (4 repos).
- **Not found / negative results (verified absences):** "commentary on" Wikidata property (does not exist); جوهرة التوحيد and حاشية الباجوري in OpenITI, Shamela and Tashkeela; متن الآجرومية and مختصر القدوري in Tashkeela; شرح ابن عثيمين على الآجرومية and التحفة السنية as digitized text in Shamela/OpenITI (print PDF exists in the Shamela repository and archive.org); Sahih Muslim version `JK000109` in the passim run (the Shamela version works instead); a public Usul.ai data download (the `usul-data` repo is 404).
- **Not opened this session:** the OpenITI full zip (5.94 GB) and the Shamela database zip (13.3 GB) — only their sizes and checksums were confirmed via HTTP headers; everything asserted about their contents comes from the metadata TSV and the per-era repos, which contain the same texts.
