# Lexile / ATOS book-level data — Chinese-language web (worker: mistral)

Area: Chinese web (Baidu/Zhihu/Douban/Gitee/GitHub/parent forums/e-commerce) and other non-English web sharing English-book reading levels. Every source below was **opened and verified** unless explicitly marked otherwise. Counts marked "counted" come from the page/file itself; "estimated" means judged from page content.

Two small sample files were downloaded (public, legitimate) into `data/lexile-sources/mistral/`:
- `gitee-simpro-english-book-level-README.md` (10 KB, full Gitee list, GPL-3.0)
- `github-miaopao-us-middle-school-booklist.md` (4.5 KB, full MiaoPao list)

## Sources, ranked by usefulness

### 1. Gitee: newthread / 常见英文书的蓝思分级 (`simpro/english-book-level`)
- URL: https://gitee.com/simpro/english-book-level (raw file: https://gitee.com/simpro/english-book-level/raw/master/README.md)
- Measures: Lexile only.
- Books: **147 entries counted** (mix of single titles and series like "Magic tree house 300L–600L"; format `Title # Lexile [age] [Chinese title]`), organised by 100L bands from 100L to 1300L, plus a "待排序" (unrated) section.
- Kinds: mostly children's/chapter books/YA (Roald Dahl, Harry Potter, Narnia, Newbery titles), a few classics (Alice's Adventures in Wonderland 890L, The Secret Garden 970L, Little Women 1300L).
- Format: Markdown README in a git repo (clone/ZIP download; easily parsed).
- Access: free download, no registration.
- Licence: **GPL-3.0** (LICENSE file in repo) — legitimately reusable.
- Examples: `Magic tree house # 300L`; `The Giver # 760L # 12 up # 记忆传授人`; `Little Women # 1300L # 10up # 小妇人`.
- Notes: community-maintained (QQ group), hasn't changed recently; README links to two 两小无猜 (lxwc.com.cn) threads that now block automated access.

### 2. 早点学英语 Lexile book-list database (zdenglish.com)
- URL: https://www.zdenglish.com/lexile
- Measures: Lexile only (plus reading-stage bands and RAZ/ORT rough correspondences).
- Books: **275 sets claimed by the site** (counted on page: the full list is on one page, series + single titles, BR to 1300L).
- Kinds: children's graded readers and chapter series, plus an "1100L 以上 原版名著/成人阅读" band with classics and adult books (The Great Gatsby, 1984, Pride and Prejudice, Moby Dick, Little Women, The Call of the Wild, Anne of Green Gables, Sherlock Holmes…).
- Format: HTML page, one flat list, structured as `Title 中文译名 | Lexile band`.
- Access: free, no registration.
- Licence: no explicit licence (site content; fine to read/hand-copy for private research).
- Examples: `The Great Gatsby 了不起的盖茨比 1090L`; `Pride and Prejudice 傲慢与偏见 1190L`; `Moby Dick 白鲸 1210L`.
- Caveat: many values are series-level or given as ranges ("1100L–1200L").

### 3. Playground forum (eijil.com): classics 必读书单 with Lexile + RAZ chart
- URL: https://eijil.com/t/topic/116
- Measures: Lexile (per book); also a RAZ-level ↔ Lexile correlation chart PDF attachment (series/level mapping).
- Books: **33 adult/world classics counted** in the 必读书单 table (author, English title, Chinese title, Lexile).
- Kinds: adult classics — exactly the kind of books our benchmark needs.
- Format: HTML forum post (+ PDF attachment).
- Access: free, no login.
- Licence: forum post, no explicit licence.
- Examples: `Pride and Prejudice 1100L`; `Don Quixote 1500L`; `Walden 1340L`; `One Hundred Years of Solitude 1410L`; `Crime and Punishment 990L`.
- Note: some individual values are debatable (Animal Farm listed 1170L), so cross-check before use as truth.

### 4. 千帆网 (qianfanedu.cn) parent book-log threads — per-book ATOS
- URL: http://qianfanedu.cn/thread-118834-1-1.html ("推荐给过渡阅读者的书单—娃这个月看的120本书，包含每本AR/字数")
- Measures: **ATOS (AR book level) + word count per book**; a sibling thread (http://qianfanedu.cn/forum.php?mod=viewthread&tid=146024) logs AR/蓝思 data for a full Magic-Tree-House-to-Harry-Potter run.
- Books: **120 books counted** (each numbered with `Title ARx.x 字数n`), all read and quiz-tested by one child; similar lists by other parents exist in the forum.
- Kinds: early readers/early chapter books (children's).
- Format: HTML forum post.
- Access: free, no login for this thread.
- Licence: forum post, no explicit licence.
- Examples: `1. Submarine Adventure AR2.3 字数890`; `2. The Willow Pattern Plot AR2.3 字数929`; `Owl at Home by Arnold Lobel AR2.7 字数1501`.
- Caveat: the best thread on the site, "从启蒙到中高章，最值得精读的100本英文儿童文学" (https://www.qianfanedu.cn/thread-208026-1-1.html), advertises AR + Lexile + word count + quiz number for 100 books but **hides the table behind login/attachments** — not usable as-is.

### 5. Douban doulists with Lexile in the comments (评语)
Four lists verified; more exist (search `蓝思 site:douban.com doulist`):
- `英文原版书蓝思值参考表` — https://www.douban.com/doulist/113427366/ — **35 books counted**, Lexile in each comment; YA + adult (e.g. `Scythe — 830L`; `The Shadow of the Wind — 990L`).
- `按蓝思值整理的童书阶梯阅读` — https://www.douban.com/doulist/37136474/ — **36 books counted**, children's, Lexile + word count in comments (e.g. `Magic Tree House 240L-750L`).
- `蓝思值低的10本英文原著` — https://www.douban.com/doulist/46495053/ — **10 books counted**, deliberately low-Lexile adult originals (e.g. `Death on the Nile 660L`; `Twilight: Eclipse 670L`; `The Little Prince 710L`).
- `蓝思值 970L-1120L` — https://www.douban.com/doulist/45739861/ — **10 classics counted** with Lexile + Amazon lookup link in each comment (e.g. Fitzgerald 1070L; Alice in Wonderland 980L; Jules Verne 1090L).
- Measures: Lexile only. Format: HTML (book + comment per entry). Access: free, comments visible without login. Licence: user posts, no explicit licence. Total ≈ 91 book-level entries across the four lists.

### 6. GitHub: MiaoPao/High-Frequency-Words — US school reading lists
- URL: https://github.com/MiaoPao/High-Frequency-Words (file: `美国中学生阅读的书单.md`, raw: https://raw.githubusercontent.com/MiaoPao/High-Frequency-Words/master/%E7%BE%8E%E5%9B%BD%E4%B8%AD%E5%AD%A6%E7%94%9F%E9%98%85%E8%AF%BB%E7%9A%84%E4%B9%A6%E5%8D%95.md)
- Measures: Lexile (only some titles annotated).
- Books: **50 books counted with a Lexile value** (out of a larger grade-by-grade list, grades 5/6–12, "American middle/high school reading").
- Kinds: middle-grade/YA fiction and non-fiction.
- Format: Markdown, free download.
- Access: free, no registration. Licence: repo has no explicit licence for the data (treat as public web content).
- Examples: `Almost Home by Joan Bauer（590L）`; `Amina's Voice by Hena Khan（800L）`; `Bud, Not Buddy by Christopher Paul Curtis（970L）`.

### 7. 小花生 (xiaohuasheng.cn) chapter-book / Newbery lists (extends the known sohu/xiaohuasheng finds)
- `章节书大全和对应兰斯指数` — https://www.xiaohuasheng.cn/blog/bd60256e3ea7e6d3 — **~150 entries estimated** (211 Lexile mentions counted), series + single titles from 180L up; includes classics at the top: `The Mysterious Adventures of Sherlock Holmes 1090L`; `Gone with the Wind 1100L`; `Treasure Island 1100L`.
- `珍藏书单 | 1990~2020纽伯瑞儿童文学奖` — https://www.xiaohuasheng.cn/blog/46c8e0df3b1a60d3 — **~31 Newbery gold-medal books counted**, each with AR + Lexile + word count (some of the summary stats are in images, per-book text values are present).
- Measures: Lexile (first list), Lexile + ATOS + word count (Newbery list). Kinds: children's/YA. Format: HTML. Access: free (app/account optional). Licence: blog posts, no explicit licence.

### 8. 澎湃新闻/The Paper reprint of a xiaohuasheng 452-book log
- URL: https://www.thepaper.cn/newsDetail_forward_17589197
- Measures: average AR + average Lexile **per series**.
- Books: **452 books/series counted** (early-chapter stage, aggregated by series in the text).
- Kinds: children's chapter series. Format: HTML. Access: free. Licence: news article, no explicit licence.
- Examples: `The Magic Tree House 平均AR 3.1 / 蓝思 510L`; `Dragon Masters 平均AR 3.4 / 蓝思 565L`; `Dinosaur Cove 平均AR 4.2 / 蓝思 672L`.
- Caveat: series averages, not per-book values.

### 9. Outshine学习笔记 tables
- `适合儿童的英文原版书籍蓝思指数对照表(180L-1300L)` — https://www.outshine.cn/view/94 — **~100 series estimated**, Lexile per series, sorted ascending. Examples: `Henry and Mudge 180-470L`; `Magic Tree House 240-500L`.
- `牛津树各级别蓝思值AR值对照表` — https://www.outshine.cn/view/77 — Oxford Reading Tree stages 1–9 with **AR + Lexile + word counts per stage**.
- Measures: Lexile (first), Lexile + ATOS + word count (second). Format: HTML. Access: free (a soft login banner shows but content is readable). Licence: blog, none explicit.

### 10. Sina blogs — adult originals and classics with Lexile
- `英文原著选书建议---难度的科学评定：Lexile值` (Nicole_SunBB) — https://blog.sina.com.cn/s/blog_d492475b0102v57f.html — ~10 **adult** originals discussed with Lexile (Agatha Christie titles ~560L, Twilight series, Wuthering Heights 880L-ish band discussion). Free HTML.
- `经典原著蓝思值，分级阅读技能upup` (GMAT官方微博) — https://blog.sina.com.cn/s/blog_9e3ad2ed0102w3g6.html — **~10 classics counted**: `Macbeth 780L`; `Oliver Twist 970L`; `Animal Farm 1170L`; `Pride and Prejudice 1100L`; `Gone with the Wind 1100L`; `The Prince 1430L`. Free HTML.
- Both small but squarely adult/classics; no explicit licence (public blog posts).

### 11. 网易 (163.com) graded-reading explainer with series table
- URL: https://www.163.com/dy/article/KQ1D73B80526A92U.html
- Measures: Lexile (series-level bands, ~40 series estimated, e.g. `Fly Guy 300L-400L`, `Pete the Cat 200L-350L`).
- Format: HTML. Access: free. Licence: article, none explicit.

### 12. E-commerce per-title annotations (当当/JD)
- 当当 China National Publications Import store product pages occasionally print a Lexile value in the blurb, e.g. `The Catcher in the Rye 蓝思值790L` — http://shop.dangdang.com/9879/pid764478.html; 京东 product pages sometimes show `蓝思值470L-600L` — https://www.jd.com/hprm/1713352b4ccfc8958ad1.html.
- Measures: Lexile only, per title, sparse (only some imported-children's-book SKUs). Format: HTML product pages. Access: free browsing. Licence: product copy. Usefulness: spot-checking single titles, not bulk data.

### 13. Baidu Wenku (百度文库) conversion/explainer documents
- e.g. `RAZ蓝思值对照表` — https://wenku.baidu.com/view/d81d4c48950590c69ec3d5bbfd0a79563d1ed477.html ; `ar和蓝思值的转换` — https://wenku.baidu.com/view/658fd528f28583d049649b6648d7c1c708a10ba0.html ; `蓝思值对照表` — https://wenku.baidu.com/view/9dbc4d5eb3717fd5360cba1aa8114431b80d8e13.html
- Measures: level-conversion charts (RAZ↔Lexile, AR↔Lexile, grade↔Lexile), a few book examples. Format: DOC/PDF preview. Access: **preview requires Baidu login; download costs Wenku credits or payment**. Licence: uploader documents. Usefulness: low for us (conversions, not book-level data, and login-walled).

## Already-known sources re-encountered (no re-report, detail only)
- The big `一文全面整理英语分级阅读书单，附蓝斯值，AR值，对照表` article circulates identically on zhihu (https://zhuanlan.zhihu.com/p/788646614), xiaohuasheng (known), sohu and 360doc mirrors — the already-known ~117-series list.
- hub.lexile.com/find-a-book/search — free official per-title lookup (known; Chinese parent blogs consistently point here).

## Best 5 (for our benchmark)
1. **Gitee simpro/english-book-level** — downloadable, GPL-3.0, 147 Lexile entries; easiest to parse programmatically; mostly children's/YA.
2. **eijil.com topic 116** — 33 adult classics with per-book Lexile; the best classic-literature find in this area; combine with the GMAT/sina classics lists for cross-checking.
3. **qianfanedu.cn thread-118834** — 120 books with per-book ATOS + word count; genuine book-level ATOS data, free HTML.
4. **Douban doulists** — ~91 book-level Lexile entries across 4 verified lists (incl. adult originals); search finds more lists cheaply.
5. **zdenglish.com/lexile** — 275 series incl. a classics/adult band; free, one page, quick to scrape by hand (no licence, read-only).

Runner-up: MiaoPao GitHub list (50 per-book Lexile values for middle/high-school books, free markdown).

## Dead ends
- **Zhihu** (zhuanlan.zhihu.com): blocks automated reading ("site does not allow automated access"). Many promising lists exist there (`近百本原版英文书单1 附蓝思值` p/31079819; `2026最全…蓝思值+AR值对照表` p/2065835931098255626; `推荐30本蓝思值1000L以上的原版书` p/414060774) — only search snippets visible; most content is mirrored on open sites listed above.
- **多课吧 doc8.com**: Lexile/AR comparison posts exist but bundle pirated PDF/MP3 ebook resources; per task rules I did not open/download — noting existence only.
- **两小无猜 lxwc.com.cn** and **爱贝亲子网 i-bei.com** (incl. a Newbery-gold-medal list sorted by Lexile at thread-76885): block automated access / login required.
- **360doc.cn, jianshu.com**: anti-bot, not readable.
- **今日头条 toutiao.com**: JavaScript required; its 蓝思值大全 article is unreadable to us (content mirrors exist elsewhere).
- **Bilibili 专栏 cv7695133**: content behind login.
- **CSDN blog (Scarlett2025, 挑选适合自己的英文原版书)**: timed out twice on open; snippets show a classics Lexile table (Secret Garden 760L, Animal Farm 1370L) but unverified — skipped.
- **qianfanedu thread-208026 (100本精读书单 with AR+Lexile+quiz)**: table hidden behind login/attachments.
- **lansreading.com (蓝思分级阅读教学系统) and readingpro.cn (新东方分级阅读)**: commercial Lexile-aligned platforms; libraries need app/registration, not openly browsable.
- **Baidu Wenku**: login + credits for downloads; mostly conversion charts anyway.
- **WeChat public-account articles / sogou weixin**: not reachable with the available tools; typically mirrors of the sohu/xiaohuasheng content anyway.
- **Leaked licensed databases**: searched for dumped Lexile Titles Database / AR quiz data on the open Chinese web (泄露/破解/下载 variants) — found nothing openly posted; nothing to report.
- **当当/京东 e-commerce**: only sporadic per-title Lexile blurbs; not a bulk source.
