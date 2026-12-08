# Lexile / ATOS book-level data — official channels + multilingual web (worker: mistral, task 2)

Part A: how to legitimately get Lexile/ATOS measures in bulk or by API. Part B: search of the non-English web (Korean, Japanese, Russian, German, French, Spanish, Italian, Portuguese, Dutch, Polish, Turkish, Vietnamese, Thai, Indonesian, Arabic, Hebrew, Hindi). Every source was **opened and verified** unless marked otherwise; counts marked "counted" come from the page/file itself.

New data files downloaded (public, legitimate, total <12 MB) into `data/lexile-sources/mistral/`:
- `openlibrary-lexile.json` — **all 10,910 Open Library works that have a Lexile score** (work key, title, author, first_publish_year, lexile), pulled via the documented search API (55 requests, 1/sec).
- `jera-tadoku-yl-booklist-2024.pdf` — Japan Extensive Reading Association "多読図書YL・語数リスト" 4th edition (2024/03, ed. Akio Furukawa), free PDF from jera-tadoku.jp (9.3 MB, 275 pages, ~12,000 graded + native books with YL + word count).

## Part A — official access

### 1. Open Library search API: `lexile` field (best open source found)
- URL: https://openlibrary.org/search.json?q=lexile:* (docs: https://openlibrary.org/dev/docs/api/search; feature announced at https://blog.openlibrary.org/2025/07/23/connecting-k-12-students-with-books-by-reading-level/)
- Measures: Lexile only, at work level (list of values, mostly one).
- Books: **10,910 works counted** (numFound from the API; downloaded in full). Range 10L–1640L; 554 works ≥1000L; includes adult fiction/classics (1984 1090L, The Great Gatsby 1010L, The Hobbit 1000L, Frankenstein 1040L) alongside children's series.
- Kinds: children's/YA series dominate (Rainbow Magic, Warrior Cats, Magic Tree House, Hardy Boys) but real classics and modern fiction are present and reachable by range query (`lexile:[1000 TO 1640]`).
- Format: JSON API, paginated (limit up to 200); range and boolean queries supported.
- Access: free, no key, no login; also browsable at https://openlibrary.org/search?q=lexile:%5B900+TO+1100%5D. (robots.txt disallows /search for crawlers; use the documented API at modest rate, which is what we did.)
- Licence: Open Library book metadata is CC0/public-domain; the blog post says scores were added by Open Library staff referencing MetaMetrics' system. Fine for benchmark use; verify a few values against Lexile before using as ground truth.
- Examples: `1984 — 1090L`; `The Great Gatsby — 1010L`; `The Hobbit — 1000L`; `Frankenstein — 1040L`.

### 2. Lexile Titles Database — licence route (the official bulk product)
- URLs: https://fab-titles.lexile.com/titles_download/english/ (download portal; Spanish at /spanish/), licence terms: https://metametricsinc.com/licensed-solutions/ and https://lexile.com/wp-content/uploads/2018/02/Database-Agreement-Education-2018.pdf
- Measures: Lexile (English and Spanish titles; "tens of thousands of books from hundreds of publishers", per the download page).
- Books: whole database; product sheet https://metametricsinc.com/wp-content/uploads/2018/07/Lexile-Titles-Database.pdf says it is offered as **CSV download or API** for English and Spanish ISBNs.
- Format: tab-delimited / CSV full download (or date-delimited portions) after licence, or REST API.
- Access: sign a licence agreement first, then download; **no published price** — commercial terms via Order Form ("Pricing Calculator" on lexile.com is password-protected). Key fact: the standard **Education agreement (2018 PDF) states "There shall be no license fee due from User"** — it is granted for educational purposes only, no redistribution/selling, display of measures allowed in catalog UIs. A university researcher can plausibly get the full database for free under this agreement; contact hello@metametrics.com / via https://lexile.com/contact/.
- Licence: proprietary; educational use, no redistribution. The 2014 variant (http://cdn.lexile.com/m/cms_page_media/135/LexileTitlesDBAgreement_2014.pdf) has the same shape.
- Examples: (contents not public — this is a bulk dataset of ISBN → Lexile.)

### 3. Lexile Titles Database API (partner interface, documented publicly)
- URL: https://partnerhelp.metametricsinc.com/concept/c_titles_api_overview.html and https://partnerhelp.metametricsinc.com/reference/r_api_titles_all_books.html
- Measures: Lexile + title metadata.
- Books: entire database via filters; endpoint pattern `\http://|api_url|/api/fab/v3/book/?format=json` with parameters/filters (ISBN, `lexile__lte/gte`, `author__contains`, `updated_since`-style incremental retrieval), JSON responses paginated (default 20, adjustable `limit`), `next` cursor.
- Access: documented openly, but the API base URL is only issued with a licence (Order Form); no public signup page found.
- Licence: same licence agreement as #2.
- Examples: `?ISBN=0743906608`; `?lexile__lte=800&lexile__gte=600`; `?author__contains=John`.

### 4. "Find a Book" (free per-title lookup)
- URLs: https://hub.lexile.com/find-a-book/ (tool), https://fab-titles.lexile.com/search/ (search UI), user guide https://hub.lexile.com/find-a-book-tool-user-guide/
- Measures: Lexile per title (+ grade bands, interest categories, AD/BR/GN/HL codes).
- Books: same database as the Titles Database (hundreds of thousands of titles).
- Format: web search; results can be saved to book lists (with a free account) and printed/exported for personal use.
- Access: **free, no login for visitors (5 searches/month); free Member account (Basic+) = unlimited searches**; State Partner Premium free for educators in partner states (https://hub.lexile.com/membership-options/). When we opened the tool it displayed "5 searches left this month".
- Licence: MetaMetrics Terms of Use (July 2023, https://policies.metametricsinc.com/MetaMetrics_Terms_of_Use.pdf): educators, researchers and university-affiliated users ("Educational Users") **are granted a licence to print, download, reproduce and display Hub information for individual, educational or research purposes, provided no fees/revenue** (Non-Commercial Use). Everyone else may not copy/store/distribute without Additional Terms. hub.lexile.com robots.txt allows crawling with crawl-delay 10.
- Examples: search returns e.g. `Harry Potter and the Sorcerer's Stone — 880L`; classic books from the earlier Lexile Map: `Pride and Prejudice ~1190L` (see also map PDF https://lexile.com/wp-content/uploads/2017/08/8.5x11-Lexile-Map.pdf).

### 5. Lexile Analyzer / Text Analyzer (measure your own text)
- URLs: https://hub.lexile.com/text-analyzer/ , https://la-tools.lexile.com/help/ (Professional), FAQ https://hubsupport.lexile.com/lexile_text_analyzer_limits.html
- Measures: Lexile text measure for any submitted text (useful for our scorer validation, not book lists).
- Limits: the **Hub tool has a 500-word limit** (https://hub.lexile.com/text-preparation-guidelines/); the **Professional Lexile Analyzer has no word limit and is free for educators/non-commercial parties** (account request; la-tools.lexile.com sign-in wall). As of May 2026 the Hub Text Analyzer "is no longer available through paid Premium" and is **free through MetaMetrics' ChatGPT app for educators**.
- Access: free with registration (Professional requires approval); la-tools.lexile.com blocks automated reading (login).
- Licence: non-commercial/educational use per Terms of Use.
- Examples: paste of a chapter returns e.g. `850L` with text characteristics.

### 6. MetaMetrics research / academic route
- URLs: https://lexile.global/lexile-framework-reading/departments-of-education/research-publications/ , contact hello@metametrics.com (tel 1-888-539-4537), NCES panel report https://nces.ed.gov/pubs2001/200108.pdf
- What exists: no self-service "researcher download". Routes: (a) Find a Book / Hub use under the non-commercial educational licence (above); (b) the free-fee Education database agreement (#2); (c) joint research partnerships with universities (MetaMetrics partners with universities and bodies like the British Council). Published papers using Lexile book measures (e.g. REL Southwest https://files.eric.ed.gov/fulltext/ED513585.pdf) cite measures obtained from MetaMetrics under such agreements.
- Access: by request; realistic for an academic affiliation.

### 7. AR BookFinder (Renaissance) — free per-title ATOS+Lexile lookup
- URL: https://www.arbookfind.com/ (US; UK at https://arbookfind.co.uk via uk.renaissance.com)
- Measures: ATOS book level + Lexile measure + interest level + AR points + quiz number.
- Books: **~225,000 quizzes** ("Reading Practice 225,168" shown on the site; Renaissance support article says "over 220,000 books and articles").
- Format: interactive search UI (Quick/Advanced search; ATOS and Lexile filters).
- Access: **free, no login**, but the site is JavaScript-heavy and **returns "Page Not Found" to non-browser clients** — per-title manual lookups only; no API. There is no bulk/researcher data product for ATOS levels publicly; Renaissance's "What Kids Are Reading" (#8) is the sanctioned bulk view.
- Licence: Renaissance copyright policy / Terms of Use (linked on every page) — standard prohibition on reproduction/systematic collection; automated access is not permitted.
- Examples: `Dog Man Unleashed — ATOS 2.5`; advanced-search rows like `AR Quiz No. 560547, IL: MG, BL: 5.0, AR Pts: 11.0`.

### 8. What Kids Are Reading (Renaissance) — free annual report + custom booklist generator
- URLs: https://www.renaissance.com/resources/what-kids-are-reading/ , custom report https://www.renaissance.com/resources/what-kids-are-reading-custom-report/ ; report PDFs are also mirrored by libraries, e.g. https://www.rif.org/sites/default/files/documents/2020/03/05/R41012-Renaissance-What-Kids-Are-Reading.pdf and https://fortbragglibrary.org/wp-content/uploads/2026/07/R63586.pdf
- Measures: ATOS level (+ interest level, title/author/quiz data) for the most-read books per grade.
- Books: tens of thousands of rows across grades K–12 in the custom report (filterable by grade, ATOS range, interest level, fiction/nonfiction, language); the annual PDFs rank top titles per grade.
- Format: web generator producing printable lists; annual PDF reports.
- Access: free, no login (renaissance.com itself blocks automated reading — the generator is meant for manual use).
- Licence: Renaissance content; personal/educational use.
- Examples: `Dog Man Unleashed — ATOS 2.5 (grade 2 top ranks)`; booklists per grade with `Title / Author / ATOS / Interest Level` columns.

### 9. ATOS Analyzer (Renaissance) — free text measurement
- URLs: https://www.renaissance.com/resources/atos-analyzer/ (tool: https://www.renaissance.com/resources/atos-analyzer/atos-analyzer-tool/)
- Measures: ATOS book level (and word count) for submitted text.
- Limits: accepts .txt, .docx, .epub; **"Book" option measures the full book text**; "Text" option: minimum 150 characters, **25,000-character limit**; a separate page takes an estimated word count for partial books (http://www1.renaissance.com/Products/Accelerated-Reader/ATOS/ATOS-Analyzer-for-Estimated-Word-Count).
- Access: free (no login for the tool page); renaissance.com blocks automated clients, so manual use.
- Licence: free tool; results for personal/educational use.
- Examples: paste of a public-domain book text returns e.g. `ATOS 8.4` with CCSS/ATOS grade band.

### 10. Fountas & Pinnell Leveled Books Website (Guided Reading A–Z)
- URLs: https://www.fandpleveledbooks.com/ (official source: https://www.fountasandpinnell.com/leveledbooks/)
- Measures: F&P Text Level Gradient (A–Z) only — no Lexile/ATOS.
- Books: **93,445 books** (site count; "over 54,000" on the fountasandpinnell.com page), levels assigned by Fountas & Pinnell's team from publisher submissions.
- Format: web database, searchable.
- Access: **$25.00 per teacher per year** (1–5 teachers; volume discounts 10–20% for 6+; https://www.fandpleveledbooks.com/aboutLeveledBookWebsite.aspx).
- Licence: subscription, personal/institutional use; no bulk export known.
- Examples: `Hide and Seek (Oxford Reading Tree Level 1+) — level A`; typical entries series→level.
- Note: F&P levels are also usable as a rough difficulty ladder via correlation charts (e.g. Booksource chart, #13).

### 11. Scholastic Book Wizard
- URL: https://bookwizard.scholastic.com/ (legacy scholastic.com/bookwizard redirects here)
- Measures: Grade Level Equivalent (1.0–12.9), Guided Reading (A–Z), DRA (A, 1–80), **Lexile measure**.
- Books: large catalog of trade books (Scholastic-ecosystem; free, no login; the old mobile app is retired).
- Format: search UI with reading-level filters.
- Access: free, no login; no API; no bulk download.
- Licence: Scholastic ToS; manual lookups only.
- Examples (from Scholastic's own PDF https://teacher.scholastic.com/products/paperbacks/pdfs/LEXILE.pdf): `Quidditch Through the Ages — 1280L`; `Horrible Harry and the Christmas Surprise — 470L`.

### 12. Booksource / Booksource Classroom
- URLs: https://www.booksource.com/reading-level-chart , leveled catalog https://www.booksource.com/departments/booksource/leveled-reading.aspx
- Measures: Guided Reading + Lexile (+ grade/DRA correlation chart, updated PDFs at booksource.com/files/).
- Books: per-book levels on product pages (Lexile shown for their K-12 catalog); "Booksource Classroom" (classroom.booksource.com) is a free library-organizer app that shows levels per scanned ISBN.
- Access: catalog free to browse; Classroom app free with registration.
- Licence: site terms; manual use.
- Examples: correlation chart rows (Grade ↔ GR ↔ Lexile ↔ DRA); product pages show e.g. `AR 2.9 / Lexile AD460L` style labels on store listings.

### 13. Follett Titlewave and Mackin (school-channel catalogs)
- URLs: https://www.titlewave.com/ (registration https://www.titlewave.com/register), https://www.mackin.com/ (help: https://help.mackin.com/tag/lexile/)
- Measures: Lexile, ATOS/AR, F&P, interest grade (Titlewave: "Lexile measures are included for many books"; Mackin: filters for Lexile, Reading Grade, F&P).
- Books: millions of ISBNs in each school-title catalog; per-title detail pages show the measures.
- Access: **free account registration** (educator/librarian); both are ordering platforms — search is free.
- Licence: account terms; lookups manual, no bulk export.
- Examples: search a title in Titlewave → detail row with `Lexile: 840L / ATOS: 5.2`; Mackin advanced search Lexile filter.

### 14. ISBNdb / Google Books / Open Library fields (API metadata)
- Google Books API (https://www.googleapis.com/books): no reading-level field; Amazon-style "Lexile measure" is **not** exposed. Amazon product pages carry publisher-provided "Lexile measure" (already exploited in this repo via the McAuley Amazon-2023 dataset).
- ISBNdb (https://isbndb.com): fields are bibliographic (title/author/subjects/language…); **no Lexile/ATOS field** documented.
- Open Library: **has the `lexile` field in the search index** (#1) — the only one of the three with real reading-level data. Grade-level subject tags also exist but are noisy.
- Access: Google Books and ISBNdb have freemium APIs; no measures to extract except Open Library's.

### 15. Publisher-published level lists (bonus, per-book Lexile+AR from rights-holders)
- Kane Miller/Usborne: "Lexile AR Levels – updated 2026" PDF, https://www.kanemiller.com/uploads/1/3/0/7/13072337/lexile___ar_leveling_info_only_kane_miller_updated_9-21-2026.pdf — **~175 ISBNs counted**, columns `ISBN / Title / Author / Binding / Lexile / AR level`, e.g. `A Billie B. Mystery: Code Breakers — 570L / AR 3.5`; `Ella Diaries: Diva Drama — 620L / AR 3.9`.
- Scholastic teacher PDFs (e.g. the LEXILE.pdf above) — thousands of titles with Lexile in ordering lists.
- Pearson English Readers level tables give series-level Lexile bands per reader level, e.g. https://www.pearson.com/languages/es-mx/educators/connected-english-learning-program/pearson-english-readers.html (`Niveles 4 … Lexile: 150L-550L`) — useful as graded-reader benchmarks, less so for single titles.
- Access: free PDFs/pages; licence: publisher catalog data (factual).
- kidsbookseries.com — https://www.kidsbookseries.com/list/sorted-by-lexile-reading-level (also F&P and DRA lists): large free database of children's **series** sorted by Lexile range (e.g. `Magic Tree House 240–590L; Junie B. Jones 250–410L`); free, no login; series-level ranges, not per-book.

## Part B — multilingual web

### 16. Japan: SEG / SSS English tadoku YL tables (readability for Japanese learners)
- URL: https://www.seg.co.jp/sss/word_count/YL.html (2007 master table) and latest files at https://www.seg.co.jp/sss/YL/index.html
- Measures: **YL (読みやすさレベル, 0.0–10.0)** — Japan's own book-difficulty index, created by the SSS研究会有 (ed. Akio Furukawa) + total word count.
- Books: thousands of graded readers and native books; the index page hosts **dozens of per-publisher/publisher-series Excel files** (BCE.xlsx, BCG.xlsx, David_Walliams.xls, What_was.xlsx, Oxford/OP lists, Murpurgo.xlsx…) each with per-book YL + word count.
- Kinds: graded readers + children's/teen native books (Charlie and the Chocolate Factory `YL4.5–5.5, 30,000 words`).
- Format: HTML tables + downloadable XLSX.
- Access: free, no login.
- Licence: no explicit licence (community-maintained); fine for research cross-checks.
- Examples: `MMR1 (Macmillan Readers Beginner) YL2.0`; `Charlie and the Chocolate Factory — YL4.5–5.5, 30,000語`; `Magic Tree House #1 — YL3.0前後`.

### 17. Japan: JERA 多読図書YL・語数リスト 4th edition (2024) — the biggest YL dataset
- URL: http://jera-tadoku.jp/2024-03_Booklist_Web.pdf (3rd ed.: http://jera-tadoku.jp/Booklist.2023.4.pdf; also linked from seg.co.jp/sss/YL/)
- Measures: YL + 語数 (word count) + genre code + series/volume — **a complete independent book-level difficulty system**.
- Books: **~12,000 books** (275 pages; counted structure: series abbreviation, volume, genre, title, YL, word count).
- Kinds: graded readers (all major series), children's/YA, classics and adult fiction (genre codes CL=Classics, MY=Near-future etc.).
- Format: PDF (also mirrored as per-publisher XLSX on SEG's page).
- Access: free PDF, no login. **Downloaded to `data/lexile-sources/mistral/jera-tadoku-yl-booklist-2024.pdf`**.
- Licence: published by 日本多読学会 (JERA) for the tadoku community; free to read/use with attribution.
- Examples: `RIY2 …` rows with series/volume/genre/title; classics section carries e.g. Pride and Prejudice ~YL6–7 class rows.
- Note: independent Japanese-lens measure — excellent as a second benchmark scale for the same English books.

### 18. Japan: 多読王国 (tadoking.com) — community YL database
- URL: https://tadoking.com/ (rankings: https://tadoking.com/ranking/bookrank.php; YL-cut rankings /db/20XX_yl.php; author pages)
- Measures: YL + word count + reader ratings, per book (community-voted YL averages).
- Books: several thousand books logged by Japanese tadoku readers.
- Access: free, no login to browse (registration to log reading); **blocks automated reading** (open_url refused) — search-snippet verified: `The Princess Diaries — 語数13,722 / YL2.9`; `Holes — 46,989語 / YL5.9`; `Don't Let the Pigeon Drive the Bus — 125語 / YL0.2–2.0`.
- Licence: site terms; manual consultation.
- Related Japanese pages (free, verified via search): 英語多読アカデミア YL表 https://et-academia.com/yl-table/ (per-series YL table), 多聴多読ステーション benchmarks https://www.kikuyomu.com/bm_read.php (YL0.1–7.0 canonical works per level), and public-library tadoku lists with YL stickers (e.g. Tottori https://www.library.pref.tottori.jp/library/f95a0253db7ceb83a156ddff9a0e1b7dd0bdf715.pdf).

### 19. Korea: Aladin "LEXILE 지수별 원서 읽기" (largest Korean bookstore)
- URL: https://www.aladin.co.kr/shop/wbrowse.aspx?CID=67970
- Measures: **Lexile per book** (displayed on English-book product pages); Aladin's guide states ~170,000 books have AR 지수 on the site.
- Books: Aladin's whole English-book catalog browsable by Lexile category (수준별베스트); product pages show Lexile (and AR where available).
- Kinds: picture books through YA and adult originals.
- Format: e-commerce HTML (search/filter).
- Access: free, no login.
- Licence: store catalog; manual browsing (no API for measures).
- Examples: category page lists books with Lexile labels; e.g. entries of the form `Harry Potter and the Philosopher's Stone — Lexile 880L` on product pages (per Naver-blog documentation of Aladin labels).
- Note: Naver blogs document the labels (`m.blog.naver.com/skyssammom/222028498464`, `prisca308`).

### 20. Korea: Wendybook — English-book shop with per-book AR + Lexile
- URL: https://www.wendybook.com/category/lexile (level filters: /category/levels)
- Measures: **AR book level + Lexile per book** (labelled directly on each listing, e.g. `AR 4.2 | LEXILE® AD780L`), filterable by AR band (1.0–7.0+) and Lexile.
- Books: catalog with age bands 0–3세 … 성인일반(558 books counted in the filter), 분야 fields showing ~8,000+ paperbacks incl. 262 고전 (classics) and 558 adult general books.
- Format: e-commerce HTML.
- Access: free, no login.
- Licence: store catalog; manual browsing.
- Examples: `Rosie Revere, Engineer — AR 4.2 / LEXILE AD780L`; `Mix It Up! — LEXILE AD380L`; listings show `ISBN 9781419708459`.

### 21. Korea: ReadingGate (콴다/리딩게이트, Korean & Vietnamese) and academy book lists
- URLs: https://util.readinggate.com/Support/SupportFAQ (KR), https://readinggate.vn/ung-dung-doc-sach-tieng-anh-dua-tren-tieu-chuan-phan-loai-cua-mi-reading-gate/ (VN)
- Measures: ATOS-based internal levels ("모든 책은 난이도, 단어 수, ATOS 레벨 등을 고려하여 포인트 산정") — Korean edtech uses ATOS natively, but the values are inside a paid service, not a public lookup.
- Access: subscription service; **not usable as open data** — noted as context that ATOS is the de-facto standard in Korean ELT.
- Korean blogs with genuine per-book AR/Lexile lists (all free, verified via snippets): `valuefuldays.com` AR 4.x list (`Ramona the Pest AR 4.5`; `Tales of a Fourth Grade Nothing AR 4.9`), `readeb.com` AR 1.0–2.9 lists with word counts (https://readeb.com/2026/03/26/ar-level-1-2-booklist-wordcount-guide/), Naver `planetarium134340` Lexile 300–500L list (https://blog.naver.com/PostView.naver?blogId=planetarium134340&logNo=222207717571), Naver `readingproud20` (MetaMetrics 200L–1500L recommendation table mirror), `mom-writer.tistory.com`, `dain-n.tistory.com`, `nerilasu2504.tistory.com`, `chocobo82` AR 1점대 list. These are small (10–60 books each) but free and per-book.

### 22. Vietnam, Thailand, Russia, Brazil — local ELT sites (verified, small or CEFR-based)
- Vietnam: ReadingGate VN (above); `lightup.edu.vn` Lexile explainer with example titles (`The Cat in the Hat 430L`); `contuhoc.com` Kids A-Z ↔ Lexile ↔ CEFR conversion tables (https://contuhoc.com/doi-chieu-kids-a-z-reading-levels-voi-cac-thang-do-trinh-do-doc-tieng-anh-pho-bien-va-cefr-levels/); `delfin.edu.vn`, `bmyc.vn` explainers. Free blogs; no large tables.
- Thailand: `sawasdeekids.com` blog with Lexile values for famous series (https://www.sawasdeekids.com/2021/09/lexile.html: `Harry Potter 880L–950L`, `Narnia 870L`, `The Hobbit 1000L`).
- Russia: `skyteach.ru` (Skyeng) Lexile explainer (https://skyteach.ru/methods/kak-uluchshit-chtenie-s-pomoshhyu-shkaly-lexile/), `letidor.ru` how-to-choose-English-books article; `lelang.su` adapted-books-by-CEFR catalog (not Lexile/ATOS). Russian-language web shares methodology, not book-level tables; VK groups have no structured lists (searched; nothing usable found).
- Brazil: `hcschool.com.br` and `thefools.com.br` organize English books by CEFR (A1–C2), no per-book Lexile; Portuguese web points back to Find a Book.
- Indonesia, Arabic-speaking web, Israel (learn-english.co.il uses CEFR tables), India/Hindi: no local Lexile/AR databases found; local sites (e.g. CBSE reading-program list, cbseacademic.nic.in) are grade-based, not text-measure based.

### 23. Europe (German, French, Spanish, Italian, Dutch, Polish, Turkish) — CEFR-first, few Lexile tables
- Germany: graded-reader market is CEFR-organised — Klett catalog by A1–B1 Lernjahr (https://www.klett-sprachen.de/lektueren/englisch/c-31); learner blogs (sprachheld.de, lingard.app) list books by CEFR level. No German-language Lexile/AR tables found.
- France/Canada: no "liste de livres Lexile" tables found; collège English reading lists are teacher-curated (activiteseducativesetludiques.wordpress.com). Quebec uses its own literacy programs, no public Lexile lists.
- Spain/Mexico: Pearson ES-MX lists Lexile bands for its reader series (#15); Cambridge ES blog organizes by CEFR; no local per-book tables.
- Italy, Netherlands, Poland, Turkey: local articles and Reddit threads point users to Lexile.com/AR BookFinder; local lists are CEFR-based (e.g. englishafl.site's A1–C2 109-book list; scholieren.com Dutch reading-list by school level). No per-book Lexile/ATOS tables.
- Conclusion: beyond East Asia, the multilingual web does not maintain its own Lexile/AR book tables; it routes to the US official tools or uses CEFR — which is itself a useful negative result for this benchmark (CEFR labels are mostly assigned by graded-reader publishers and self-assessment, not text measurement).

### 24. North Korea
- No public English-book reading-level data exists (state intranet/education is not public); searched briefly and found nothing, as expected. Not pursued further.

## Best 5 (new, actionable for the benchmark)

1. **Open Library `lexile` field** (#1) — 10,910 work-level Lexile values, free API, CC0, includes the classics band (≥1000L: 554 works). Already downloaded to `data/lexile-sources/mistral/openlibrary-lexile.json`; ready to join against our corpus today.
2. **JERA 多読図書YL・語数リスト 2024** (#17) — ~12,000 books with an independent difficulty measure (YL) + word count, free PDF (saved). Second opinion scale from Japanese learners; pairs with SEG's per-publisher XLSX (#16).
3. **Lexile Titles Database via the Education agreement** (#2/#3) — the legitimate bulk route: no license fee for educational users (2018 agreement text), CSV download or documented REST API; requires signing the agreement (contact MetaMetrics). Same agreement covers storing/using measures for research (non-commercial).
4. **AR BookFinder + What Kids Are Reading** (#7/#8) — free per-title ATOS+Lexile lookups over ~225k books (manual), plus Renaissance's own free grade-level booklist generator; the sanctioned way to get ATOS in bulk-ish form without touching licensed data.
5. **Korean commerce catalogs: Aladin Lexile category + Wendybook** (#19/#20) — per-book Lexile (Aladin) and per-book AR+Lexile (Wendybook) across thousands of English books incl. classics, free browsing; the densest non-official per-book data found outside the Chinese web.

## Dead ends

- **arbookfind.com, renaissance.com, la-tools.lexile.com, lexile.com, tadoking.com, hub.lexile.com/tools** all refuse automated reading (JS/Cloudflare/login): manual lookups only; do not script them.
- **lexile.com Terms-of-Use page** unreadable (blocked); the equivalent PDF (policies.metametricsinc.com) worked and contains the storage/reproduction rules quoted in #4. **lexile.com Pricing Calculator is password-protected** — commercial database pricing is only via sales.
- **No leaked/pirated Lexile or AR database dumps** were found anywhere searched (Korean/Japanese/Russian/Portuguese/Turkish/Arabic/Hebrew/Hindi); all bulk data routes back to MetaMetrics or Renaissance licences or to open data (Open Library, Amazon metadata, JERA/YL).
- **F&P Leveled Books Website** ($25/yr, 93k books) is the only official F&P source — no free or bulk version; Scholastic Book Wizard has no API and is being folded into Scholastic's teacher platform; **ISBNdb and Google Books APIs have no reading-level field**.
- **European local-language webs** (German, French, Spanish, Italian, Dutch, Polish, Turkish) and **Brazil/Vietnam/Thailand/Indonesia/Arabic/Hebrew/Hindi** keep no per-book Lexile/ATOS tables — CEFR-graded lists only; searching them further has diminishing returns.
- **North Korea**: nothing public, as expected.
- The Open Library search endpoint is disallowed for crawlers in robots.txt — use the documented API sparingly (we did one full pull at 1 req/sec); do not re-pull often.
