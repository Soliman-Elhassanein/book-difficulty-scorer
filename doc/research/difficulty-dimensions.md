# What makes a book hard: dimensions to score on their own

Step 1 research for the book-level scorer. This file merges seven worker reports into one view. The full reports, with every reference, are in [`raw/`](raw/).

| Source | GLM 5.3 (Mistral Vibe) | Gemini 4 Neon (Antigravity) |
|---|---|---|
| Research papers | [research-glm.md](raw/research-glm.md) | [research-google.md](raw/research-google.md) |
| Reddit | [reddit-glm.md](raw/reddit-glm.md) | [reddit-google.md](raw/reddit-google.md) |
| GitHub | [github-glm.md](raw/github-glm.md) | [github-google.md](raw/github-google.md) |
| General web | — | [web-google.md](raw/web-google.md) |

A second round (December 2026) looked only at the Arabic problems found while calibrating: [arabic-data-agy.md](raw/arabic-data-agy.md) (labelled Arabic data), [arabic-vocab-glm.md](raw/arabic-vocab-glm.md) (vocabulary resources) and [arabic-methods-glm.md](raw/arabic-methods-glm.md) (sentence splitting, tashkeel, register, language models). What came of it is in [../calibration.md](../calibration.md).

A third round looked at classical Arabic and the Islamic sciences, whose study ladders and matn/sharh/mukhtasar pairs give same-content difficulty data: [classical-ladders-glm.md](raw/classical-ladders-glm.md) (which book comes at which level, per science), [classical-corpora-glm.md](raw/classical-corpora-glm.md) (OpenITI, Shamela, KITAB alignments and verified text pairs) and [classical-methods-glm.md](raw/classical-methods-glm.md) (readability of classical text, and why a sharh should read easier than its matn).

## The short answer

All seven reports agree on one point: **score several dimensions on their own, then combine them.** A single number hides why a book is hard. Two books with the same score can be hard for different reasons: one for rare words, one for long tangled sentences, one because it is unvoweled Arabic with dialect dialogue ([Collins-Thompson 2014](https://doi.org/10.1075/itl.165.2.01col); [Vajjala 2022](https://aclanthology.org/2022.lrec-1.574/)). Coh-Metrix, ETS TextEvaluator and the Arabic SAMER and BAREC projects all moved from one formula to sets of features for this reason ([Graesser et al. 2011](https://doi.org/10.3102/0013189X11413260); [Sheehan et al. 2014](https://doi.org/10.1086/678294)).

The merged list has 10 dimensions:

| # | Dimension | EN | AR | Can we compute it? | Weight of evidence |
|---|---|:-:|:-:|---|---|
| 1 | Vocabulary load (rarity, known-word coverage) | ✓ | ✓ | Easy | Strongest single predictor in both languages |
| 2 | Lexical variety and figurative language | ✓ | ✓ | Variety easy; idioms hard | Medium |
| 3 | Word-level mental load (age of acquisition, concreteness) | ✓ | weak | Easy in EN; few Arabic norms | Strong in EN |
| 4 | Syntax (sentence and clause structure) | ✓ | ✓ | Easy (length) to medium (parsing) | Strong |
| 5 | Morphology (clitics, roots and patterns) | minor | **critical** | Medium (CAMeL Tools) | Strong for Arabic |
| 6 | Discourse and cohesion (how sentences link) | ✓ | weak | Medium in EN; no Arabic tool | Strong in EN; unstudied in AR |
| 7 | Conceptual load and predictability | ✓ | ✓ | Medium (language-model perplexity) | Medium |
| 8 | Tashkeel (diacritics) and script | — | **critical** | Easy to count; ambiguity is medium | Strong, but the effect depends on the reader |
| 9 | Register: MSA vs dialect vs Classical (archaic style in EN) | minor | **critical** | Medium (dialect ID models) | Strong for decoding; little direct readability work |
| 10 | Whole-book shape (length, hard chapters, dialogue share, genre) | ✓ | ✓ | Easy | Used by Lexile and ATOS |

Two more came up that the tool should track but **not** count as language difficulty:
- **Content maturity**, kept apart from reading level. ATOS uses Interest Levels (`LY`/`MY`/`UY`), Lexile uses codes such as `AD` (adult-directed) and `HL` (high-low), and Arabi21 has a "content suitability" criterion ([web-google.md §1.7](raw/web-google.md)). Without this, easy language would wrongly suggest a children's book.
- **Pictures and layout** (picture-to-text ratio, font size). This matters for early readers but little for adult novels, and plain text can't show it ([web-google.md §1.9](raw/web-google.md)).

Reddit also raised **emotional or subject difficulty** (grief, violence, heavy themes). It is real for readers but is not a language skill, so it is out of scope here ([reddit-glm.md, Dimension 8](raw/reddit-glm.md)).

---

## 1. Vocabulary load

**What it measures:** how many of a book's words a reader is likely not to know.

**How it is computed:**
- Mean and high-percentile word rarity (log frequency or Zipf score) against a big reference corpus.
- Share of words outside a graded list: Dale–Chall's 3,000 familiar words in English; SAMER's 5-level lexicon in Arabic ([Al Khalil et al. 2020](https://aclanthology.org/2020.lrec-1.373/)).
- Average word length in letters or syllables (Flesch, ARI, LIX, OSMAN all use it).
- Proper nouns (character and place names) should be removed first, or they count as "unknown" words ([github-google.md §3](raw/github-google.md); the `cefrpy` repo does this with spaCy NER).

**Arabic catch:** frequency must be counted on **lemmas**, not surface words. Clitics and inflection split one word into many surface forms, so a raw-word count makes Arabic look rarer than it is ([Al Khalil, Habash & Jiang 2020](https://aclanthology.org/2020.lrec-1.373/); [Elmadani et al. 2025](https://arxiv.org/abs/2502.13520)). Plain news-corpus frequency also marks everyday children's words as rare, which is why human-graded lists like SAMER help.

**Evidence:** word rarity is the strongest single predictor in English and Arabic models ([Crossley, Skalicky & Dascalu 2019](https://doi.org/10.1111/1467-9817.12283); [Saddiki et al. 2018](https://aclanthology.org/W18-3703/)). Reddit learners also name unknown-word density as the main thing that makes a book hard ([reddit-glm.md](raw/reddit-glm.md)).

**Tools:** `wordfreq` (EN and AR; its data stopped updating in 2021), SUBTLEX-US, TAALES, LFTK, the SAMER lexicon (26,578 lemmas in the 2020 paper; the GitHub add-on lists 40K), Aralex.

## 2. Lexical variety and figurative language

**What it measures:** how many different words a book uses, plus idioms, set phrases and rhetorical style (*balagha* in Arabic).

**How it is computed:** plain type–token ratio falls as text gets longer, so it is useless across whole books. Use length-stable measures instead: **MTLD** or **MATTR** ([McCarthy & Jarvis 2010](https://doi.org/10.3758/BRM.42.2.381)). Idiom and figurative density has no ready tool. Reddit users name it often but offer no method ([reddit-google.md §2](raw/reddit-google.md)).

**Tools:** `LexicalRichness`, `lexical_diversity` / TAALED. Both work for any language.

## 3. Word-level mental load (mostly English)

**What it measures:** effort to recall and picture a word, beyond how rare it is: age of acquisition, concreteness (*stone* vs *sovereignty*), and how many people know the word.

**How it is computed:** look each content word up in published norm lists and take the mean and upper percentiles.

**Evidence:** these norms explain comprehension beyond raw frequency ([Crossley et al. 2019](https://doi.org/10.1111/1467-9817.12283)). Concreteness is a main factor in Coh-Metrix and TextEvaluator.

**Languages:** strong for English ([Kuperman et al. 2012](https://doi.org/10.3758/s13428-012-0210-4) age of acquisition, 30k words; [Brysbaert et al. 2014](https://doi.org/10.3758/s13428-013-0403-5) concreteness, 40k; [Brysbaert et al. 2019](https://doi.org/10.3758/s13428-018-1077-9) prevalence, 62k). Large Arabic norms are lacking, so Arabic would have to rely on SAMER levels instead.

## 4. Syntax

**What it measures:** how hard sentences are to parse in working memory.

**How it is computed:**
- Mean sentence length and its spread (cheapest and still strong).
- Clauses per T-unit, dependent clauses, complex nominals ([L2SCA, Lu 2010](https://doi.org/10.1075/ijcl.15.4.02lu)).
- Parse-tree depth, and mean dependency distance between linked words.
- Arabic extras: *idafa* chain depth, nominal vs verbal sentences, and long *wa-* chains. Arabic prose uses few full stops, so naive sentence length runs too long ([Nassiri, Cavalli-Sforza & Lakhouaja 2023](https://doi.org/10.1145/3571510)).

**Evidence:** syntax adds predictive power beyond vocabulary ([Petersen & Nenkova 2008](https://aclanthology.org/D08-1020.pdf); [Vajjala & Meurers 2012](https://aclanthology.org/W12-2019/)). But plain sentence length is almost as good as costly parse features once other features are present ([Feng et al. 2010](https://aclanthology.org/C10-2032/)). Arabic formulas use sentence length only. No Arabic library for deeper syntax features exists yet ([github-glm.md §7](raw/github-glm.md)).

**Tools:** spaCy or Stanza parsers (both languages), LFTK, TextDescriptives (dependency distance), CamelParser (Arabic).

## 5. Morphology (critical for Arabic)

**What it measures:** how much grammar is packed inside each word. In Arabic one written word can hold a whole phrase: وبالكتاب = "and with the book".

**How it is computed:**
- Proclitics and enclitics per token.
- Surface words per lemma, and lemmas per root.
- Ambiguity: valid analyses per unvoweled word, from a morphological analyzer.
- Share of rare verb forms, broken plurals and passive participles ([Boudelaa & Marslen-Wilson 2010](https://doi.org/10.3758/BRM.42.2.481); [Saiegh-Haddad 2018, MAWRID](https://doi.org/10.1177/0022219417720460); Crossref dates this paper 2017).

**Evidence:** adding morphology features raised Arabic accuracy to 94.8% for native-speaker texts and 72.4% for learner texts ([Saddiki et al. 2018](https://aclanthology.org/W18-3703/)). High morphological density hurts reading comprehension ([Dyslexia 2024](https://doi.org/10.1002/dys.1761)). BAREC's best models used a richer word segmentation ("D3Tok") ([Elmadani et al. 2025](https://arxiv.org/abs/2502.13520)).

**Rule this sets for the tool:** in Arabic, segment and lemmatize first. Word length, rarity and sentence length all change depending on how words are split.

**Tools:** CAMeL Tools (active; morphology, segmentation, diacritization, dialect ID), Farasa.

## 6. Discourse and cohesion

**What it measures:** how well sentences link to each other.

**How it is computed:** word and noun overlap between neighbouring sentences, similarity between sentence embeddings, density of connectives (*because, therefore*), entities per sentence, and story vs expository cues ([Graesser et al. 2011](https://doi.org/10.3102/0013189X11413260); [Crossley, Kyle & Dascalu 2019](https://doi.org/10.3758/s13428-018-1142-4); [Barzilay & Lapata 2008](https://aclanthology.org/J08-1001/)).

**Evidence:** discourse relations were among the strongest predictors of human ratings ([Pitler & Nenkova 2008](https://aclanthology.org/D08-1020/)). One catch: narrative fiction stays easy even with little explicit overlap, while informational books need high cohesion. Scores should be read per genre.

**Languages:** English tools are mature (Coh-Metrix, TAACO, TRUNAJOD). **No Arabic equivalent exists, and no research measures this for Arabic.** Embedding similarity (for example with CAMeLBERT) is the only route that works today.

## 7. Conceptual load and predictability

**What it measures:** how much the text assumes the reader already knows, and how dense its ideas are, even when the words look simple.

**How it is computed:**
- Idea density: propositions per word, from POS tags ([CPIDR, Brown et al. 2008](https://doi.org/10.3758/BRM.40.2.540)).
- **Language-model perplexity:** how surprised a model is by each word. Dense arguments, metaphors and idioms push it up. It works for any language with a model ([Collins-Thompson & Callan 2005](https://doi.org/10.1002/asi.20243); [Martinc, Pollak & Robnik-Šikonja 2021](https://aclanthology.org/2021.cl-1.6/)).
- Share of technical terms; abstractness (the reverse of concreteness).

**Evidence:** language-model features had the highest single predictive power in [Feng et al. 2010](https://aclanthology.org/C10-2032/). Background knowledge can matter more than reading skill: in the "baseball study", weak readers who knew baseball recalled more than strong readers who didn't ([Recht & Leslie 1988](https://www.yesataretelearningtrust.net/Portals/0/Effect-of-Prior-Knowledge-on-Good-and-Poor-Readers-Memory-of-Text.pdf)).

**Limit:** the text alone cannot tell whether *this* reader knows the topic. The tool can score general abstractness. Topic familiarity has to come from the reader.

## 8. Tashkeel and script (Arabic only)

**What it measures:** whether short vowels are written, and how many unvoweled words could be read more than one way (كتب = *kataba* "wrote", *kutiba* "was written", *kutub* "books").

**How it is computed:** share of letters carrying diacritics (none, partial, full); share of tokens with more than one valid voweled reading (from CAMeL Tools); OSMAN also scores text with and without tashkeel ([El-Haj & Rayson 2016](https://aclanthology.org/L16-1038/)).

**Evidence: the effect flips with reader skill.**
- For children and learners, diacritics clearly help decoding and comprehension ([Abu-Rabia 2001](https://doi.org/10.1023/A:1008147606320)).
- For skilled adult readers, **full** diacritics crowd the page and slightly slow reading. Diacritics only on ambiguous words help ([Hermena et al. 2015](https://doi.org/10.1037/xhp0000032); [Hermena et al. 2021](https://doi.org/10.1371/journal.pone.0259987)).

So the tool should score **ambiguity left unresolved**, not "more diacritics = easier". Reddit learners name missing tashkeel as one of the biggest barriers ([reddit-glm.md, Dimension 4](raw/reddit-glm.md)).

**Tools:** CAMeL Tools, `pyarabic` (detect and strip), Mishkal (add vowels automatically).

## 9. Register: MSA, dialect and Classical

**What it measures:** how far the book's Arabic is from what the reader speaks or studied. Many novels mix MSA narration with dialect dialogue. Classical texts add archaic words. English has a smaller version: archaic or dialect-heavy fiction.

**How it is computed:** per-sentence probabilities for MSA, Classical and each dialect; how often the text switches; share of words found only in MSA or Classical ([CAMeL Tools dialect ID / MADAR, Salameh, Bouamor & Habash 2018](https://aclanthology.org/C18-1113/); [CAMeLBERT, Inoue et al. 2021](https://aclanthology.org/2021.wanlp-1.10/)).

**Evidence:** the gap between spoken dialect and MSA lowers decoding accuracy from childhood through the teen years (Saiegh-Haddad & Schiff 2016, cited in [research-google.md](raw/research-google.md); **its DOI does not exist in Crossref, so treat this citation as unverified**). Most Arabic readability corpora (BAREC, SAMER, MoSAR) are MSA only, so no study ties dialect share directly to a difficulty score.

**Reader side:** dialect dialogue is hard for an MSA-trained learner but easy for a native speaker of that dialect. Classical Arabic is hard for both groups.

## 10. Whole-book shape

**What it measures:** things only visible across the whole book.

**How it is computed:** total length; scoring fixed slices or chapters and reporting the median plus the 90th percentile (Lexile scores 125-word slices); dialogue-to-narration share; number of distinct characters; genre; whether the book is a translation ([research-google.md §1.9](raw/research-google.md); [reddit-google.md §9](raw/reddit-google.md)).

**Why it matters:** Lexile and ATOS switched from hand-picked samples to full-book scans because samples misjudge uneven books. Most research corpora (CLEAR, DARES, BAREC) only label sentences or short passages. A cross-domain test found that Arabic models trained on news **degrade badly on books** ([BEA 2026](https://aclanthology.org/2026.bea-1.52.pdf)).

---

## Existing formulas and systems

**English formulas.** Flesch Reading Ease, Flesch–Kincaid, Gunning Fog, SMOG, Coleman–Liau, ARI, Dale–Chall, LIX. All mix sentence length with word length or rarity, and all ignore cohesion and concepts ([DuBay 2004](https://files.eric.ed.gov/fulltext/ED490073.pdf); formulas listed in [github-google.md §2.1](raw/github-google.md)). Reddit's main complaint is that they "measure the words chosen, not the material", and they were built for native speakers ([reddit-glm.md](raw/reddit-glm.md)).

**English systems:**
- **Lexile:** word frequency plus sentence length, with readers and books on one scale ([technical report](https://metametricsinc.com/wp-content/uploads/2017/07/Stenner_Burdick_Sanford__Burdick-_The_LFR_Technical_Report.pdf)). Many readers distrust its book rankings; Reddit's example is *Don Quixote* scoring above *Ulysses*.
- **ATOS:** full-book scans that add total word count.
- **Coh-Metrix:** five main easability components.
- **TextEvaluator:** eight separate dimensions.

**Arabic formulas:**
- **Al-Heeti (1984):** word length only.
- **Al-Ajlan, Al-Khalifa & Al-Salman (2008):** an early automatic readability study ([IEEE ICDIM](https://doi.org/10.1109/icdim.2008.4746711)).
- **AARI** (Al-Tamimi et al. 2014): character-based ([IAJIT PDF](https://ccis2k.org/iajit/PDF/vol.11,no.4/5200.pdf); the server returned 503 when checked). Its raw character count makes it unusable on whole books as it stands.
- **OSMAN** (El-Haj & Rayson 2016): adapts Flesch to Arabic and handles tashkeel. It ships in `textstat`.

**Arabic leveling systems in use** (from [web-google.md §2.3](raw/web-google.md)):
- **Miqyas Al Dhad** (Alef Education with MetaMetrics, the company behind Lexile). It puts Arabic readers and texts on one shared scale, like Lexile does for English. It was calibrated on 70M+ words, 8,000+ texts and about 110,000 students in nine countries. It scores morphology, syntax, vocabulary and cohesion; its weights are not public. It has an online [text analyzer](https://www.miqyasaldhad.com/en/text-analyzer) that we could use to **check our Arabic scores**, if its terms allow.
- **Arabi21 / Hanada Taha-Thomure:** 19 levels and 10 criteria, including tashkeel, closeness to spoken dialect, text authenticity and length ([site](https://hanadataha.com/groundbreaking/lveling-system/)). BAREC's 19 levels are based on it. Kutubee, Nahla wa Nahil and We Love Reading level their books with it.
- **I Read Arabic** (23 levels), **Asafeer**, and **ReadNative**, which grades MSA text by top-1,000 and top-3,000 word coverage.
- Graded readers remove tashkeel in steps: full at beginner levels, only on ambiguous words in the middle, none at advanced levels ([Lingualism](https://lingualism.com/blogs/the-lingualism-blog/how-to-use-graded-readers-to-learn-any-language)).

A 2023 survey found these formulas weak on Arabic, and that formulas made for any language (LIX, ARI) give nearly flat scores ([Nassiri, Cavalli-Sforza & Lakhouaja 2023](https://doi.org/10.1145/3571510)).

**Arabic corpora and models:**
- **SAMER:** 5 levels; a lemma lexicon, a leveled corpus, and a 15-novel simplification corpus ([Alhafni et al. 2024](https://arxiv.org/abs/2404.18615)).
- **DARES:** 13,335 Saudi textbook items ([El-Haj et al. 2024](https://aclanthology.org/2024.determit-1.10/)).
- **BAREC:** 69,441 sentences on **19 levels** from kindergarten to postgraduate ([Elmadani, Habash & Taha-Thomure 2025](https://arxiv.org/abs/2502.13520); [shared task](https://github.com/CAMeL-Lab/barec-shared-task-2025)). The best shared-task systems reached QWK ≈ 83 (QWK is an agreement score; 100 = perfect match with the human labels).

**Neural and LLM models.** Fine-tuned transformers beat feature-only models on data like what they were trained on. Mixing transformers with hand-made features works best on small datasets ([Lee, Jang & Lee 2021](https://aclanthology.org/2021.emnlp-main.834/)). Zero-shot GPT-4 scores track human judgments better than the classic formulas ([Trott & Rivière 2024](https://arxiv.org/abs/2410.14028)). **ReadMe++** gives CEFR levels for both English and Arabic sentences ([repo](https://github.com/tareknaous/readme)).

---

## Matching a reader to a book

Three working approaches turned up. They fit together.

**1. Known-word coverage (both languages).** This is the best-backed rule and the one learners actually use.

| Known words in the book | Meaning | Source |
|---|---|---|
| 98% or more | comfortable, unassisted reading | [Hu & Nation 2000](https://eric.ed.gov/?id=EJ626518); [Kremmel 2023](https://doi.org/10.1111/lang.12622) replication |
| 95–97% | stretch; works with some effort | same |
| under ~90% | frustrating, dictionary work | Reddit consensus ([reddit-glm.md](raw/reddit-glm.md)) |

There are three catches:
- **Count running words, not unique words.** LingQ shows the share of *unique* words a reader doesn't know. About 15–20% unknown unique words often equals 95–98% *running*-word coverage. Counting raw inflected forms also makes Arabic look far harder than it is, so match on lemmas ([LingQ forum](https://forum.lingq.com/t/the-percentage-of-unknown-words-indicator-uses-the-wrong-metric-in-my-humble-opinion/28557)).
- Comprehension rises **steadily** with coverage; there is no sudden jump at 95%. Even 98% coverage gave only about 70% comprehension ([Schmitt, Jiang & Grabe 2011](https://doi.org/10.1111/j.1540-4781.2011.01146.x)). Coverage alone under-predicts difficulty, so the other dimensions still count.
- **Arabic needs far more words.** English needs about 4–5k word families for 95% and about 8–9k for 98% ([Nation 2006](https://doi.org/10.3138/cmlr.63.1.59)). Arabic needs about 9k lemmas for 95% and about 14k for 98% ([Masrai & Milton 2017](https://doi.org/10.1080/09571736.2016.1258720)). The units differ, but the gap is large either way. **Each language needs its own scale.**

**2. Reader and book on one scale (Lexile / Rasch).** Calibrate so that reader ability equal to book difficulty means about 75% comprehension. Lexile's target window runs from about 100 points below to 50 points above the reader. That window is a ready-made definition of "comfortable" and "slightly harder" ([research-google.md §3.1](raw/research-google.md)). There is no open-source version of this for either language ([github-glm.md §7](raw/github-glm.md)).

**3. Anchor books.** Readers mark a finished book; the tool suggests neighbours just above and below it. LearnNatively does this for Japanese ([reddit-google.md](raw/reddit-google.md)). This is close to what the `books finished` command does.

**Ways to estimate the reader's own level:**
- Short yes/no vocabulary tests: **LexTALE** for English ([Lemhöfer & Broersma 2012](https://pmc.ncbi.nlm.nih.gov/articles/PMC3356522/)) and **LexArabic** for Arabic ([2023](https://link.springer.com/article/10.3758/s13428-023-02286-z)).
- A personal known-words list, as in LingQ.
- Books the reader has already rated.

**A word of caution.** Timothy Shanahan, a reading researcher, notes there is little evidence that strict level matching speeds up growth. Level scores work best as broad bands, adjusted for the reader's interest and background ([Shanahan](https://www.shanahanonliteracy.com/blog/which-text-levels-should-we-teach-with)). That supports showing a range of books, not one "correct" level.

**Native-speaker grades don't fit adult learners.** Adult learners handle abstract ideas well but struggle much more with unvoweled homographs, dialect dialogue and idioms ([Xia, Kochmar & Briscoe 2016](https://aclanthology.org/W16-0502/); [Saddiki et al. 2018](https://aclanthology.org/W18-3703/)). The tool should know whether the reader is a native speaker or a learner, per language.

**Theory behind "slightly harder":** Krashen's *i+1*, input a little above the current level ([Krashen 1982](https://www.sdkrashen.com/content/books/principles_and_practice.pdf)).

---

## What this means for our tool

1. **Score each dimension separately** and show them to the reader, plus one combined score. Show chapter-level peaks, not just the book average.
2. **Arabic pipeline order:** normalize, segment and lemmatize with CAMeL Tools, then compute everything else. The first prototype counted raw surface words, which skewed its Arabic rarity and word-length numbers; the tool now uses CAMeL lemmas.
3. **Remove proper nouns** before counting rare words.
4. **Keep English and Arabic on separate scales**, and set comfort and stretch bands from known-word coverage (98% comfortable, 95–97% stretch) or a Lexile-like window.
5. **Personalize** with native-speaker vs learner status per language, plus rated books, and optionally a LexTALE or LexArabic test.
6. **Good first set** (cheap, well-supported, works in both languages): vocabulary coverage, MTLD, sentence length, morphology (AR), tashkeel ambiguity (AR), register mix (AR), language-model perplexity, and chapter variance.

## What was built from this

The tool in `book_difficulty/` implements dimensions 1, 2, 4–8 and 9 (dialect share), plus whole-book length and per-chapter scores. Weights are fitted on CLEAR (English) and BAREC (Arabic), with every dimension at least 5% of the score, and Arabic vocabulary uses the SAMER lexicon's levels; see [../calibration.md](../calibration.md). Dimension 3 (word-level mental load) is left out: English norms exist, but there are no large Arabic ones, so it couldn't work the same way in both languages. Classical Arabic has no detector of its own; it shows up through vocabulary rarity, predictability and the "not MSA" share. Content maturity and layout stay out, as decided above.

## Known gaps

- No research measures discourse or cohesion for Arabic.
- No Arabic formula has been tested on whole books; corpora cover sentences or short passages.
- No study links dialect share to a difficulty score.
- Arabic age-of-acquisition and concreteness norms are small or missing.
- `wordfreq` data stopped updating in 2021.

## Reference check

The first six raw reports cite 334 URLs. The general web report's links are counted separately below.

**Non-Reddit links (185):**
- **150 load.**
- **28 are blocked by publishers** for scripts (403): Wiley, Taylor & Francis, ACM, SAGE, ResearchGate. Every DOI among them resolves in Crossref to the paper named, except the one below.
- **The rest** (no response, 404 or 503) are mostly sites that timed out or refused scripts. Two are parsing slips: a trailing colon on the `pyarabic` and `mishkal` repo links.

**Problems found:**
- **Saiegh-Haddad & Schiff 2016** (`10.1080/10888438.2016.1174309`) is **not in Crossref**. Treat it as unverified.
- The 2023 ACM survey of Arabic readability is by **Nassiri, Cavalli-Sforza & Lakhouaja**. `research-glm.md` wrongly credits it to El-Haj & Rayson.
- `research-glm.md` flags two of its own references as only partly verified: the 2026 tashkeel review and the BAREC table columns.

**General web report (64 links):** 48 load. The other 16 are real sites that blocked scripts (403), rate-limited (429) or timed out.

**Reddit links (149) were not checked**, because Reddit blocks scripts. The GLM worker notes its quotes come from search-result snippets.
