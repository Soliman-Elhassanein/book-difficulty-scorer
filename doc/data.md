# Data

Every dataset the project uses: what it is, where it comes from, its licence, how to get it, where it's stored, and which code reads it. Nothing in this document is stored in git. The `data/` and `results/` folders are gitignored, and only the fitted numbers (`book_difficulty/weights.json`, `book_difficulty/levels.json`) are committed.

**Contents:**
- [Folder layout](#folder-layout)
- [Training and evaluation corpora](#training-and-evaluation-corpora)
- [Lexicons and models](#lexicons-and-models)
- [Book texts](#book-texts)
- [Catalogue metadata](#catalogue-metadata)
- [Published levels (Lexile, ATOS, grade)](#published-levels-lexile-atos-grade)
- [Coverage analysis: which labelled books can we get the text of?](#coverage-analysis-which-labelled-books-can-we-get-the-text-of)
- [Licences and terms](#licences-and-terms)

## Folder layout

```text
data/                         raw inputs, downloaded or added by hand (gitignored)
  books/                      book files to score with `books check` / `books next`
  calibration/                CLEAR (clear.xlsx) and BAREC (barec-{train,dev,test}.parquet)
  benchmark/                  OneStopEnglish, UniversalCEFR, Gutenberg texts and the Arabic benchmark sets
  lexicons/                   psycholinguistic norms (English), SAMER and CA/MSA tables (Arabic)
  standard-ebooks/            the Standard Ebooks catalogue, train-*.parquet
  gutenberg/                  the Project Gutenberg English collection, train-*.parquet; selected.parquet
  catalogs/                   pg_catalog.csv, goodbooks-10k/, openlibrary/, Standard Ebooks subjects, amazon/
  lexile-sources/             published Lexile / ATOS lists, by the search run that found them (claude/ codex/ glm/ mistral/)
  libby/                      the Libby (OverDrive) catalogue dump and its extracts
  pd-catalogs/                public-domain catalogues used for the coverage analysis
results/                      everything computed from data/ (gitignored, rebuildable)
  library.db                  every scored book (SQLite; schema in how-it-works.md)
  calibration/                CLEAR and BAREC measures, cached per scorer version
  benchmark/                  benchmark measures, reports, lexile/ (external benchmark)
  joint/                      training report and one row per labelled text (training.md)
  gutenberg/, standard-ebooks/  run logs, worker shards, failures of the catalogue scoring runs
  lexile-search/              search reports for Lexile / ATOS sources (copied to doc/research/lexile-sources/)
personal/                     a reader's own ratings and test results (gitignored)
```

Approximate sizes: `data/gutenberg` 11 GB, `data/catalogs` 14 GB (mostly the Amazon metadata), `data/libby` 6 GB, `data/benchmark` 0.9 GB, `data/standard-ebooks` 0.4 GB.

## Training and evaluation corpora

These are the labelled texts the score is trained and tested on. [training.md](training.md) explains how they're used.

| Dataset | Downloaded by | Stored in | Size | Label | Licence |
|---|---|---|---|---|---|
| [CLEAR](https://github.com/scrosseye/CLEAR-Corpus) (CommonLit Ease of Readability; Crossley et al. 2023) | `calibrate.py` (automatic) | `data/calibration/clear.xlsx` | 4,724 passages | teacher pairwise-comparison ease (`BT_easiness`) | CC BY-NC-SA 4.0 |
| [BAREC](https://huggingface.co/datasets/CAMeL-Lab/BAREC-Corpus-v1.0) (Elmadani, Habash & Taha-Thomure 2025) | `calibrate.py` | `data/calibration/barec-*.parquet` | 1,922 Arabic documents | 19-level sentence readability | CC BY-SA 4.0 |
| [OneStopEnglish](https://github.com/nishkalavallabhi/OneStopEnglishCorpus) (Vajjala & Lučić 2018) | `benchmark_en.py` | `data/benchmark/onestop.zip` | 189 articles × 3 levels | Elementary / Intermediate / Advanced | CC BY-SA 4.0 |
| [UniversalCEFR Cambridge exams](https://huggingface.co/datasets/UniversalCEFR/cambridge_exams_en) | `benchmark_en.py` | `data/benchmark/cambridge_exams.json` | 331 passages | CEFR A2–C2 | CC BY-NC-SA 4.0 |
| [UniversalCEFR ELG](https://huggingface.co/datasets/UniversalCEFR/elg_cefr_en) | `benchmark_en.py` | `data/benchmark/elg_cefr_en.json` | 712 texts (711 with 80+ words are used) | CEFR A1–C2 | CC BY-NC 4.0 |
| Book tiers, McGuffey readers, same-content pairs, translation ladders | `benchmark_en.py` (Gutenberg ids fixed in the code) | `data/benchmark/gutenberg/<id>.txt` | 32 books, 7 books, 23 pairs, 16 books | set by hand before scoring | public domain (Project Gutenberg) |
| Amazon grade ranges | `amazon_levels.py` + matching | see [Published levels](#published-levels-lexile-atos-grade) | 541 matched books | publisher grade range | research use |
| Arabic benchmark sets (Emarati textbooks, DARES, GLOSS, AraEyebility, Hindawi, OpenITI ladders) | `benchmark.py` | `data/benchmark/` | see [calibration.md](calibration.md#arabic-benchmark) | grades, CEFR, levels | per source |

**Notes:**
- **Benchmark scope:** `benchmark_en.py` uses a balanced 300-text sample of ELG; the training uses all 711.
- **Gutenberg book texts** are fetched one at a time from `https://www.gutenberg.org/cache/epub/<id>/pg<id>.txt` and cleaned of Project Gutenberg's licence framing (`extract._clean_txt`). Editors' footnotes are dropped for the editions listed in `benchmark_en.STRIP_NOTES`.

## Lexicons and models

All are downloaded automatically on first use.

| Resource | Used for | Source | Licence |
|---|---|---|---|
| Kuperman et al. 2012 age-of-acquisition ratings | `aoa`, `aoa_p90` | `english.AOA_URL` → `data/lexicons/kuperman-aoa.txt` | research use |
| Brysbaert et al. 2014 concreteness ratings | `abstract` | `english.CONC_URL` → `data/lexicons/brysbaert-concreteness.txt` | research use |
| Brysbaert et al. 2019 word prevalence | `prev_hard`, vocabulary test filter | `english.PREV_URL` → `data/lexicons/brysbaert-prevalence.csv` | research use |
| `wordfreq` Zipf frequencies | `zipf_cont`, coverage, vocabulary test | Python package | Apache-2.0 (data CC BY-SA 4.0) |
| spaCy `en_core_web_sm` | sentences, parse, parts of speech, names | Python package | MIT |
| `tareknaous/readabert-en` | `readabert`, `readabert_p90` | Hugging Face | Apache-2.0 |
| `EleutherAI/pythia-410m` | `bits` (predictability) | Hugging Face | Apache-2.0 |
| SAMER Readability Lexicon, CAMeL CA/MSA frequency lists, CAMeL Tools, Stanza, `aubmindlab/aragpt2-base`, `CAMeL-Lab/readability-arabertv2-d3tok-reg` | Arabic measures | see [how-it-works.md](how-it-works.md) | per source |

## Book texts

Whole books that get scored into `results/library.db`. The library is used for the external benchmark, for the Amazon-grade training set, and for setting the stretch.

| Source | `source` in the database | How to get it | Books scored | Code |
|---|---|---|---:|---|
| `data/books/` | `local` | add files by hand (`.epub`, `.mobi`/`.azw`/`.azw3`, `.txt`, `.pdf`) | 102 public-domain classics used in the examples and benchmarks | `cli.py` |
| [Standard Ebooks](https://standardebooks.org/) via the Hugging Face dataset [`Nelathan/standardebooks`](https://huggingface.co/datasets/Nelathan/standardebooks) | `standard-ebooks` | download `data/train-*.parquet` into `data/standard-ebooks/` | 1,233 | `standard_ebooks.py run` |
| Project Gutenberg, English, via [`sedthh/gutenberg_english`](https://huggingface.co/datasets/sedthh/gutenberg_english) (48,284 books, 10.7 GB) | `gutenberg` | download the 37 `data/train-*.parquet` files into `data/gutenberg/` | 823 | `gutenberg.py select`, then `run` |

**About the Gutenberg selection:**
- **Why only some books:** scoring all 48k Gutenberg books would take many hours, and most have no published level to compare with. So `gutenberg.py select` keeps only English books whose title and author match a published Lexile, ATOS or Amazon grade row, and that aren't already scored from `data/books` or Standard Ebooks. Where Gutenberg has several editions, the longest wins. The selection is saved to `data/gutenberg/selected.parquet` (832 books).
- **What failed:** 6 books couldn't be scored, because the dataset holds only their contents page or a fragment (Gutenberg keeps those books' text in separate HTML files).
- **What was removed:** 3 more were found truncated and deleted from the database: *The Rime of the Ancient Mariner*, *Hippolytus; The Bacchae* and *The Sky Is Falling*.

**Licences:** Standard Ebooks are released into the public domain (CC0). Project Gutenberg texts are public domain in the United States, and the `sedthh/gutenberg_english` packaging is MIT-licensed.

## Catalogue metadata

`catalogs.py` adds genres and reader ratings to every scored book. The matching is by title and author surname; see [how-it-works.md](how-it-works.md#data-files).

| Source | Stored in | Licence |
|---|---|---|
| Project Gutenberg catalogue (`pg_catalog.csv`, ~75k books) | `data/catalogs/pg_catalog.csv` | public domain |
| Standard Ebooks subject pages | `data/catalogs/standard-ebooks-subjects.json` | CC0 |
| [goodbooks-10k](https://github.com/zygmuntz/goodbooks-10k) (Goodreads, to 2017) | `data/catalogs/goodbooks-10k/` | CC BY-SA 4.0 |
| Open Library search API (genres, ratings) | `data/catalogs/openlibrary/` (response cache) | CC0 |

## Published levels (Lexile, ATOS, grade)

These values are **used only to evaluate** the score (the external benchmark) and to fit the separate Lexile/ATOS **estimators**. They're never used to train the score. The exception is Amazon's grade ranges, which are one of the training sets. How they're matched, filtered and used is in [external-benchmark.md](external-benchmark.md).

| Source | What it has | Size | How it was obtained | Stored in | Read by |
|---|---|---|---|---|---|
| **Amazon Reviews 2023** book metadata (Hou et al. 2024, McAuley Lab) | Lexile, grade range, reading age | 118,148 books with a Lexile, 304,813 with a grade range, 274,512 with a reading age (no ATOS) | download [`meta_Books.jsonl`](https://huggingface.co/datasets/McAuley-Lab/Amazon-Reviews-2023/resolve/main/raw/meta_categories/meta_Books.jsonl) (14.7 GB) into `data/catalogs/amazon/`, then `uv run python -m book_difficulty.amazon_levels` | `data/catalogs/amazon/lexile_books.jsonl` | `lexile_benchmark.py` |
| **Libby / OverDrive catalogue** | Lexile, ATOS, interest level, grade-range reading level | 8,475,354 records; **242,766 distinct titles with a level** (205,352 Lexile, 118,489 ATOS, 81,075 both; 235,875 English) | the `libby_records` metadata dump published by Anna's Archive (a Sept 2024 snapshot of Libby's own title records, 6.1 GB zstd JSON lines, BitTorrent); then `uv run python -m book_difficulty.libby` | `data/libby/annas_archive_meta__aacid__libby_records__20240911T184811Z--20240911T184811Z.jsonl.seekable.zst` → `data/libby/libby_levels.csv` | `lexile_benchmark.py` |
| **Open Library `lexile` field** | Lexile | 11,015 editions / 10,910 works | Open Library search and query APIs (`lexile:[0 TO 3000]`; see [the source report](research/lexile-sources/claude.md)) | `data/lexile-sources/claude/openlibrary_lexile_*.csv` | `lexile_benchmark.py` |
| **OverDrive sample** (one library's catalogue, 300 searches) | Lexile, ATOS, interest and reading level | 300 rows | OverDrive's public catalogue search, one query per title | `data/lexile-sources/claude/overdrive_sample_lapl.csv` | `lexile_benchmark.py` |
| **Publisher, school and library lists** (Capstone, Lerner First Avenue Classics, Holiday House, Rosen, TCM, Orca, Pinellas myON, Brownsburg, OBOB, Classic Learning Test and others) | Lexile and/or ATOS, sometimes word count or guided-reading level | from ~50 to ~1,200 rows each | downloaded PDFs and spreadsheets, converted to CSV with columns `title,author,isbn,lexile,atos,…` | `data/lexile-sources/{codex,glm}/*.csv` (sources in `pdfs/`, `sheets/`) | `lexile_benchmark.py` (any CSV with that header) |

**Where the lists came from:** they were found by several search runs, and each run's report (source, URL, measures, counts, terms) is in [research/lexile-sources/](research/lexile-sources/). The Libby record format matches the public OverDrive "Thunder" API: each title has a `levels` list such as `[{"id": "atos", "value": "6"}, {"id": "lexile", "value": "1270"}, {"id": "interest-level", …}, {"id": "reading-level", …}]`.

**What `libby.py` keeps:** one row per OverDrive title id, with title, subtitle, author(s), publisher, imprint, format (e-book, audiobook), language, ISBNs, Lexile, ATOS, interest level and reading level. In Libby, a Lexile of `0` means "not measured" and is dropped. BR (beginning reader) values appear as negative numbers.

**Cross-check:** 266 of 294 titles in the separate OverDrive sample have exactly the same values in the dump; most of the rest were re-measured between 2024 and 2026.

## Coverage analysis: which labelled books can we get the text of?

A published level is only useful for evaluation if we have the book's full text. Searched once, with these results (files in `data/libby/` and `data/pd-catalogs/`):

| Question | Answer |
|---|---|
| How many Libby records with a level match a text we have (48,284 Gutenberg + library)? | 22,982 records, but only **1,527 distinct works** (classics appear in many editions; *Pride and Prejudice* has 206) |
| How many of our texts get a Libby value? | 1,375 (Lexile 1,289; ATOS 619) |
| How many Libby editions with a level match **no** text we have? | 212,099 editions, 152,197 distinct works (`data/libby/missing_editions.csv`) |
| Of the 76,898 Libby works with an ATOS (adaptations removed), how many are public domain? | Using author birth and death years from the [Open Library authors dump](https://openlibrary.org/developers/dumps) (CC0): 43,488 authors have no dates (almost all living writers), 31,345 were born after 1910 or died after 1955, and 1,477 died before 1956. Requiring that Gutenberg also lists the author with the same name and dates (to remove name collisions) leaves **421, of which we already have 236**. List: `data/libby/public_domain_candidates.csv` |
| Do larger public-domain collections add more? | Full Project Gutenberg catalogue: 81 more works. [Common Pile](https://huggingface.co/datasets/common-pile/pre_1929_books) pre-1929 books and [Library of Congress books](https://huggingface.co/datasets/common-pile/library_of_congress), estimated from one sample file each: at most ~230 and ~100. |
| Would fuzzy title matching find more? | A word-level title match (`rapidfuzz` token-set ratio ≥ 90, same author surname) finds 196 candidates among the 76,793 unmatched ATOS works, about half of them real (typos like "Great Expecatations", "Paperback Book" suffixes). Most "same surname" candidates are different authors sharing a surname. |

**Conclusion:** the books with an ATOS are overwhelmingly modern school reading still under copyright. Legal full-text collections add at most a few hundred more books. The legal route to modern books' statistics is [HathiTrust Extracted Features](https://analytics.hathitrust.org/datasets): per-page token counts for millions of volumes, including in-copyright ones. It would support the Lexile/ATOS estimators' inputs but not the full score, and it isn't used yet.

## Licences and terms

- **Lexile®** is a trademark of MetaMetrics and **ATOS®** of Renaissance Learning. The published values collected here are used for private evaluation only. They aren't redistributed: no file containing them is committed, and the reports in `results/benchmark/lexile/` stay out of git.
- **The Libby dump** is a third-party scrape of OverDrive's public catalogue, not an official OverDrive release. It contains metadata only (no book content), and the project uses only its level fields. OverDrive's official API, which requires registration, is the sanctioned route for bulk catalogue access.
- **Non-commercial terms:** CLEAR (CC BY-NC-SA), the UniversalCEFR sets (CC BY-NC / BY-NC-SA) and the psycholinguistic norms are licensed for non-commercial research. A commercial use of this project would need different training data.
- **No text in git:** no book text, corpus text or lexicon is stored in the repository. Every script downloads or reads them from `data/`.
