import json
import math
import zipfile

import pytest

from book_difficulty import arabic, cli, english, extract, predict, reader, score, store, vocabtest

EASY = "The cat sat on the mat. The dog ran to the park. I like my red ball. We play in the sun. " * 60
HARD = ("Notwithstanding epistemological reservations, the phenomenological hermeneutics of intersubjectivity, "
        "which presupposes an ontological substratum irreducible to empirical verification, nonetheless "
        "engenders methodological antinomies that contemporary jurisprudence has scarcely acknowledged. ") * 20
EASY_AR = "ذهب الولد إلى البيت. أكل الولد الخبز. لعب الولد مع أخيه في الحديقة. " * 30
HARD_AR = ("إن الإشكاليات الإبستمولوجية المتعلقة بالتأويلات الفينومينولوجية للذاتية المتبادلة "
           "تفترض ركيزة أنطولوجية لا تختزل في التحقق التجريبي والاستقراء المنهجي. ") * 20

# a small, fixed calibration so these tests don't depend on the real weights.json
TEST_CONFIG = {
    "anchors": {"n95": [3.6, 4.5], "words": [3.3, 5.4], "mtld": [40, 110], "sentence_len": [12, 35],
                "sent_len_p90": [18, 45], "depth": [3.5, 8], "overlap": [0.6, 0.2], "conn": [1, 5], "bits": [7, 11],
                "zipf_cont": [-5.2, -3.8], "poly_3syl": [0.02, 0.20], "prev_hard": [0.0, 0.20],
                "aoa": [5.0, 8.5], "aoa_p90": [7.5, 12.5], "abstract": [-3.8, -2.4],
                "noun_mods": [0.3, 0.9], "passive": [0.0, 0.35],
                "readabert": [1.8, 5.2], "readabert_p90": [2.5, 6.0],
                "clitics": [0.3, 0.8], "bplural": [0.02, 0.1], "ambig": [0.2, 0.6], "dialect": [0.0, 0.5],
                "classical": [-0.5, 1.0], "samer": [1.4, 2.6], "samer_hard": [0.1, 0.4],
                "barec": [8.0, 14.0], "barec_p90": [10.0, 16.0]},
    "weights": {"vocabulary": 0.25, "word_load": 0.15, "variety": 0.05, "syntax": 0.20, "cohesion": 0.05,
                "predictability": 0.05, "morphology": 0.05, "tashkeel": 0.05, "register": 0.05, "readability": 0.10,
                # English scores each measure on its own (v8 calibration)
                "zipf_cont": 0.1, "poly_3syl": 0.05, "prev_hard": 0.05, "aoa": 0.1, "aoa_p90": 0.05, "abstract": 0.05,
                "sentence_len": 0.1, "sent_len_p90": 0.05, "depth": 0.05, "noun_mods": 0.05, "passive": 0.05,
                "readabert": 0.1, "readabert_p90": 0.05, "bits": 0.05, "mtld": 0.05, "overlap": 0.025, "conn": 0.025},
}


@pytest.fixture(autouse=True)
def fixed_config(monkeypatch):
    monkeypatch.setattr(score, "config", lambda lang: TEST_CONFIG)


# ---- text extraction ----

def test_chapter_headings_split_the_text():
    body = ("word " * 400 + "\n")
    text = f"Title page\n\nCHAPTER I. The Start\n{body}\nChapter 2\n{body}\nCHAPTER III\n{body}"
    chapters = extract._merge_small(extract._split_headings(text))
    assert [t for t, _ in chapters] == ["CHAPTER I. The Start", "Chapter 2", "CHAPTER III"]  # title page merged in


def test_table_of_contents_is_not_chapters():
    body = "word " * 1200
    toc = "Contents\nPART ONE\n 1. The Inn\nPART TWO\n 2. The Ship\nCHAPTER 1. The Inn\n\n" + "front matter " * 400
    text = toc + f"\nPART ONE--At Home\nCHAPTER 1. The Inn\n{body}\nPART TWO--At Sea\nCHAPTER 2. The Ship\n{body}"
    titles = [t for t, _ in extract._merge_small(extract._split_headings(text))]
    assert titles == ["Opening", "CHAPTER 1. The Inn", "CHAPTER 2. The Ship"]  # parts too small, merged in


def test_ordinary_words_after_letter_are_not_headings():
    assert not extract.HEADING.search("letter was to this effect:--")
    assert extract.HEADING.search("Part Twenty-One") and extract.HEADING.search("Chapter XII. The End")


def test_arabic_chapter_headings():
    body = "كلمة " * 400
    text = f"الفصل الأول\n{body}\nالفصل الثاني\n{body}\nالفصل الثالث\n{body}"
    assert len(extract._merge_small(extract._split_headings(text))) == 3


def test_epub_follows_spine_order(tmp_path):
    path = tmp_path / "b.epub"
    with zipfile.ZipFile(path, "w") as z:
        z.writestr("META-INF/container.xml", '<container><rootfile full-path="OEBPS/c.opf"/></container>')
        z.writestr("OEBPS/c.opf", '<package><manifest><item id="a" href="a.xhtml"/><item id="b" href="b.xhtml"/>'
                                  '</manifest><spine><itemref idref="b"/><itemref idref="a"/></spine></package>')
        z.writestr("OEBPS/a.xhtml", "<html><body><h1>Second</h1><p>" + "alpha " * 400 + "</p></body></html>")
        z.writestr("OEBPS/b.xhtml", "<html><body><h1>First</h1><p>" + "beta " * 400 + "</p></body></html>")
    assert [t for t, _ in extract.read_chapters(path)] == ["First", "Second"]


def test_epub_keeps_only_the_story(tmp_path):
    pages = [("Copyright", "rights " * 400), ("Chapter One", "alpha " * 400), ("", "untitled " * 400),
             ("Chapter Two", "beta " * 400), ("Epilogue", "gamma " * 400),
             ("Reading Group Guide", "questions " * 400), ("", "excerpt " * 400)]
    path = tmp_path / "b.epub"
    with zipfile.ZipFile(path, "w") as z:
        z.writestr("META-INF/container.xml", '<container><rootfile full-path="c.opf"/></container>')
        items = "".join(f'<item id="p{i}" href="p{i}.xhtml"/>' for i in range(len(pages)))
        spine = "".join(f'<itemref idref="p{i}"/>' for i in range(len(pages)))
        z.writestr("c.opf", f"<package><manifest>{items}</manifest><spine>{spine}</spine></package>")
        for i, (title, body) in enumerate(pages):
            z.writestr(f"p{i}.xhtml", f"<html><body>{f'<h1>{title}</h1>' if title else ''}<p>{body}</p></body></html>")
    assert [t for t, _ in extract.read_chapters(path)] == ["Chapter One", "Untitled part 3", "Chapter Two", "Epilogue"]


def test_epub_chapters_start_at_toc_anchors_inside_files(tmp_path):
    # files split by page count: chapter 2 starts mid-file; headings are images; notes are dropped
    path = tmp_path / "b.epub"
    with zipfile.ZipFile(path, "w") as z:
        z.writestr("META-INF/container.xml", '<container><rootfile full-path="c.opf"/></container>')
        z.writestr("c.opf", '<package><manifest><item id="a" href="a.html"/><item id="b" href="b.html"/>'
                            '<item id="ncx" href="toc.ncx"/></manifest><spine toc="ncx"><itemref idref="a"/>'
                            '<itemref idref="b"/></spine></package>')
        z.writestr("toc.ncx", "<ncx><navMap>"
                   '<navPoint><navLabel><text>1. Start</text></navLabel><content src="a.html"/></navPoint>'
                   '<navPoint><navLabel><text>2. Middle</text></navLabel><content src="a.html#p9"/></navPoint>'
                   '<navPoint><navLabel><text>Notes</text></navLabel><content src="b.html#n1"/></navPoint>'
                   "</navMap></ncx>")
        z.writestr("a.html", '<html><body><h1><img src="x.svg"/></h1><p>' + "one " * 400 +
                   '</p><p id="p9">' + "two " * 400 + "</p></body></html>")
        z.writestr("b.html", "<html><body><p>" + "more " * 400 + '</p><p id="n1">' + "note " * 400 + "</p></body></html>")
    chapters = extract.read_chapters(path)
    assert [t for t, _ in chapters] == ["1. Start", "2. Middle"]
    assert "two" not in chapters[0][1] and "more" in chapters[1][1] and "note" not in chapters[1][1]


def test_epub3_nav_document_gives_titles(tmp_path):
    path = tmp_path / "b.epub"
    with zipfile.ZipFile(path, "w") as z:
        z.writestr("META-INF/container.xml", '<container><rootfile full-path="OPS/c.opf"/></container>')
        z.writestr("OPS/c.opf", '<package><manifest><item id="nav" href="nav.xhtml" properties="nav"/>'
                                '<item id="a" href="text/a.xhtml"/><item id="b" href="text/b.xhtml"/></manifest>'
                                '<spine><itemref idref="a"/><itemref idref="b"/></spine></package>')
        z.writestr("OPS/nav.xhtml", '<html><body><nav epub:type="toc"><ol><li><a href="text/a.xhtml">Chapter 1</a></li>'
                                    '<li><a href="text/b.xhtml">Chapter 2</a></li></ol></nav></body></html>')
        for name, word in (("a", "alpha"), ("b", "beta")):
            z.writestr(f"OPS/text/{name}.xhtml", f"<html><body><p>{word} " * 400 + "</p></body></html>")
    assert [t for t, _ in extract.read_chapters(path)] == ["Chapter 1", "Chapter 2"]


def test_kindle_file_reads_titles_from_pages(tmp_path, monkeypatch):
    import sys
    import types
    page = ('<html><body><p>Contents</p><p>1 Start 2 End</p><mbp:pagebreak/><p>PART ONE</p>'
            '<mbp:pagebreak/><p>1</p><p>The Start</p><p>' + "alpha " * 400 + '</p><mbp:pagebreak/>'
            '<p>THE QUIET CHAPTER</p><mbp:pagebreak/><p>' + "beta " * 400 + '</p><mbp:pagebreak/>'
            '<p>Acknowledgments</p><p>' + "thanks " * 400 + '</p></body></html>')
    (tmp_path / "book.html").write_text(page)
    fake = types.SimpleNamespace(extract=lambda p: (str(tmp_path / "unpacked"), str(tmp_path / "book.html")))
    monkeypatch.setitem(sys.modules, "mobi", fake)
    (tmp_path / "b.mobi").write_bytes(b"")
    chapters = extract.read_chapters(tmp_path / "b.mobi")
    # numbered title kept over the "PART ONE" divider; a title page names the next page; extras dropped
    assert [t for t, _ in chapters] == ["1 The Start", "THE QUIET CHAPTER"]


def test_language_detection():
    assert extract.detect_language(EASY) == "en"
    assert extract.detect_language(EASY_AR) == "ar"


def test_clean_txt_strips_licence_longer_than_the_book():
    licence = "INDEMNITY - You agree to indemnify the Foundation. " * 400  # a picture book is shorter than this
    text = ("*** START OF THE PROJECT GUTENBERG EBOOK PETER RABBIT ***\nOnce upon a time there were four "
            "little Rabbits.\n*** END OF THE PROJECT GUTENBERG EBOOK PETER RABBIT ***\n" + licence)
    assert extract._clean_txt(text).strip() == "Once upon a time there were four little Rabbits."


def test_clean_txt_strips_pg_boilerplate_and_illustrations():
    text = ("Header legal\n*** START OF THE PROJECT GUTENBERG EBOOK DEMO ***\n"
            "[Illustration]\nBody line one.\n[Illustration: Plate 1]\nBody line two.\n"
            "*** END OF THE PROJECT GUTENBERG EBOOK DEMO ***\nFooter license\n")
    cleaned = extract._clean_txt(text)
    assert "Header legal" not in cleaned and "Footer license" not in cleaned
    assert "[Illustration" not in cleaned
    assert "Body line one." in cleaned and "Body line two." in cleaned


# ---- English ----

def test_easy_english_measures_below_hard():
    easy, hard = (score.raw_measures(english.sentences([("", t)])) for t in (EASY, HARD))
    assert easy["n95"] < hard["n95"]
    assert easy["sentence_len"] < hard["sentence_len"]
    assert easy["depth"] < hard["depth"]
    for key in ("aoa", "abstract", "zipf_cont", "poly_3syl", "noun_mods", "readabert"):
        assert easy[key] < hard[key]


def test_names_do_not_count_as_rare_words():
    plain = "John walked to the shop and bought some bread for his mother. " * 30
    names = "Zarathustrian Quillfeather walked to the shop and bought some bread for his mother. " * 30
    a, b = (score.raw_measures(english.sentences([("", t)])) for t in (plain, names))
    assert a["n95"] == b["n95"]


def test_english_long_sentences_are_sliced_not_dropped():
    long_sent = " ".join(["word"] * 180) + "."
    sents = english.sentences([("", long_sent)])
    assert len(sents) == 2 and sum(s["n"] for s in sents) == 180
    raw = score.raw_measures(sents)
    assert raw["sent_len_p90"] >= 30


def test_english_overlap_uses_jaccard():
    sents = [
        {"ch": 0, "n": 4, "ranks": [1, 2, 3, 4], "lemmas": ["a", "b", "c", "d"], "depth": 3,
         "content": {"a", "b"}, "conn": 0},
        {"ch": 0, "n": 4, "ranks": [1, 2, 3, 4], "lemmas": ["a", "e", "f", "g"], "depth": 3,
         "content": {"a", "e", "f"}, "conn": 0},
    ] * 10
    raw = score.raw_measures(sents)
    assert raw["overlap"] < 0.5  # binary bool(a & b) would be 1.0


def test_english_clean_person_span_and_all_caps_common_words(monkeypatch):
    monkeypatch.setattr(english, "_add_readability", lambda sents: None)
    sents = english.sentences([("", "John Smith's book in London covered COMMONWEALTH matters carefully.")])
    assert "Tom's book in London" in sents[0]["text"]
    assert "Tom Tom" not in sents[0]["text"]
    assert "commonwealth" in sents[0]["lemmas"]


def test_english_vocab_test_filters_proper_names():
    assert not vocabtest._is_test_word("gamboa", "en")
    assert not vocabtest._is_test_word("robyn", "en")
    assert vocabtest._is_test_word("scimitar", "en")
    assert vocabtest._is_test_word("homebrew", "en")


def test_benchmark_en_scores_both_v5_and_v6_configs():
    from book_difficulty import benchmark_en
    raw_v6 = {
        "zipf_cont": -4.5, "poly_3syl": 0.11, "prev_hard": 0.08,
        "aoa": 6.8, "aoa_p90": 10.0, "abstract": -3.1,
        "mtld": 75, "sentence_len": 23.5, "sent_len_p90": 31.5, "depth": 5.75,
        "noun_mods": 0.6, "passive": 0.15, "overlap": 0.4, "conn": 3, "bits": 9,
        "readabert": 3.5, "readabert_p90": 4.2, "words": 10000, "n95": 10000,
    }
    v5_cfg = {
        "anchors": {k: TEST_CONFIG["anchors"][k]
                    for k in ("n95", "mtld", "sentence_len", "depth", "overlap", "conn", "bits", "words")},
        "weights": {"vocabulary": 0.2, "variety": 0.05, "syntax": 0.4, "cohesion": 0.05, "predictability": 0.3},
    }
    assert 0 <= benchmark_en.book_score(raw_v6, v5_cfg) <= 100
    assert benchmark_en.book_score(raw_v6, TEST_CONFIG, neural=True) != benchmark_en.book_score(
        {**raw_v6, "readabert": 5.2, "readabert_p90": 6.0}, TEST_CONFIG, neural=True
    )
    assert benchmark_en.book_score(raw_v6, TEST_CONFIG, neural=False) == benchmark_en.book_score(
        {**raw_v6, "readabert": 5.2, "readabert_p90": 6.0}, TEST_CONFIG, neural=False
    )


# ---- Arabic ----

def test_arabic_counts_clitics_vowels_and_skips_names():
    sents = arabic.sentences([("", "وبالكتاب تعلم الولد في القاهرة. كَتَبَ الوَلَدُ الدَّرْسَ.")])
    first, second = sents
    assert first["clitics"] >= 3          # و + ب + ال on وبالكتاب, ال on الولد
    assert "قاهرة" not in first["lemmas"]  # a place name is not vocabulary
    assert second["voweled"] == 3 and second["ambig"] == 0


def test_function_words_are_never_ambiguous():
    (s,) = arabic.sentences([("", "إلى في على من")])
    assert s["ambig"] == 0


def test_easy_arabic_measures_below_hard():
    easy, hard = (score.raw_measures(arabic.sentences([("", t)])) for t in (EASY_AR, HARD_AR))
    assert easy["n95"] < hard["n95"]
    assert easy["samer"] < hard["samer"]  # SAMER readability level of the words, 1-5
    assert easy["sentence_len"] < hard["sentence_len"]


def test_arabic_vocabulary_comes_from_samer_levels():
    assert score.dimension_measures("ar")["vocabulary"] == ["samer", "samer_hard"]
    assert score.dimension_measures("en_groups")["vocabulary"] == ["zipf_cont", "poly_3syl", "prev_hard"]
    assert score.dimension_measures("en")["zipf_cont"] == ["zipf_cont"]  # English: one component per measure
    dims = score.dimensions({"samer": 2.0, "samer_hard": 0.25, "n95": 99999, "words": 5000}, "ar")
    assert dims["vocabulary"] == 50  # halfway between the SAMER anchors; n95 no longer counts for Arabic


def test_araseg_handles_diacritics_without_stripping_output():
    from book_difficulty import segment
    voweled = "ذَهَبَ الوَلَدُ إِلَى البَيْتِ. أَكَلَ الوَلَدُ الخُبْزَ."
    bare = arabic.dediac(voweled)
    seg_v, seg_b = segment.split(voweled), segment.split(bare)
    assert [len(s) for s in seg_v] == [len(s) for s in seg_b]
    assert any(arabic.HARAKAT.search(w) for s in seg_v for w in s)


def test_arabic_keeps_backoff_words_and_lm_punctuation(monkeypatch):
    monkeypatch.setattr(arabic, "ca_msa_llr", lambda: {"الولد": -0.2})
    monkeypatch.setattr(arabic, "_add_dialect", lambda sents: None)
    monkeypatch.setattr(arabic, "_add_depth", lambda sents: None)
    monkeypatch.setattr(arabic, "_add_readability", lambda sents: None)
    monkeypatch.setattr(arabic, "_bert_disambiguator", lambda: None)
    sents = arabic.sentences([("", "ذهب الولد، إلى زبرجدقحط.")])
    assert any("زبرجدقحط" in s["lemmas"] for s in sents)
    assert "،" in sents[0]["text"]


def test_register_takes_max_of_dialect_and_classical():
    dims = score.dimensions({"dialect": 0.0, "classical": 1.0}, "ar")
    assert dims["register"] == 100.0


def test_arabic_overlap_uses_jaccard():
    sents = [
        {"ch": 0, "n": 4, "ranks": [1, 2, 3, 4], "lemmas": ["a", "b", "c", "d"], "depth": 3,
         "content": {"a", "b"}, "conn": 0, "clitics": 0, "bplural": 0, "ambig": 0, "voweled": 0,
         "dialect": False, "samer": [1.0], "samer_hard": 0},
        {"ch": 0, "n": 4, "ranks": [1, 2, 3, 4], "lemmas": ["a", "e", "f", "g"], "depth": 3,
         "content": {"a", "e", "f"}, "conn": 0, "clitics": 0, "bplural": 0, "ambig": 0, "voweled": 0,
         "dialect": False, "samer": [1.0], "samer_hard": 0},
    ] * 10
    raw = score.raw_measures(sents)
    assert raw["overlap"] < 0.5  # binary bool(a & b) would be 1.0


def test_benchmark_scores_both_v7_and_v8_configs():
    from book_difficulty import benchmark
    raw_v8 = {
        "samer": 2.0, "samer_hard": 0.25, "mtld": 75, "sentence_len": 23.5, "sent_len_p90": 31.5,
        "depth": 5.75, "overlap": 0.4, "conn": 3, "bits": 9, "clitics": 0.55, "bplural": 0.06,
        "ambig": 0.4, "dialect": 0.0, "classical": 1.0, "barec": 11.0, "barec_p90": 13.0, "words": 10000,
    }
    v7_cfg = {
        "anchors": {k: v for k, v in TEST_CONFIG["anchors"].items()
                    if k not in ("samer_hard", "sent_len_p90", "classical", "barec", "barec_p90")},
        "weights": {k: v for k, v in TEST_CONFIG["weights"].items() if k != "readability"},
    }
    assert 0 <= benchmark.book_score(raw_v8, v7_cfg) <= 100
    assert benchmark.book_score(raw_v8, TEST_CONFIG, neural=True) != benchmark.book_score(
        {**raw_v8, "barec": 14.0, "barec_p90": 16.0}, TEST_CONFIG, neural=True
    )
    assert benchmark.book_score(raw_v8, TEST_CONFIG, neural=False) == benchmark.book_score(
        {**raw_v8, "barec": 14.0, "barec_p90": 16.0}, TEST_CONFIG, neural=False
    )


# ---- predictability ----

@pytest.mark.parametrize("lang,easy,hard", [("en", EASY[:400], HARD[:400]), ("ar", EASY_AR[:300], HARD_AR[:300])])
def test_hard_text_is_less_predictable(lang, easy, hard):
    assert predict.bits_per_word(easy, lang) < predict.bits_per_word(hard, lang)


# ---- scoring ----

def test_mtld_rises_with_variety():
    assert score.mtld(["a", "b"] * 200) < score.mtld([f"w{i}" for i in range(400)])


def test_reversed_anchor_means_falling_value_is_harder():
    anchors = {"overlap": [0.6, 0.2]}
    assert score.scale(0.6, "overlap", anchors) == 0 and score.scale(0.2, "overlap", anchors) == 100


def test_missing_dimensions_are_left_out_of_the_mean():
    assert score.combine({"aoa": 80}, "en") == 80


def test_too_little_text_is_refused():
    with pytest.raises(ValueError):
        score.score_book(english.sentences([("", "Too short.")]), "en")


def test_book_score_lists_chapters():
    chapters = [("One", EASY * 2), ("Two", HARD * 3)]  # each over MIN_SECTION_WORDS, so not merged
    result = score.score_book(english.sentences(chapters), "en", ["One", "Two"])
    titles = [s["title"] for s in result["sections"]]
    assert titles == ["One", "Two"] and result["sections"][0]["score"] < result["sections"][1]["score"]


def test_rescore_from_saved_measures_matches_full_scoring(monkeypatch):
    full = score.score_book(english.sentences([("One", EASY * 2), ("Two", HARD * 3)]), "en", ["One", "Two"])
    again = score.rescore(full, "en")
    assert again["score"] == full["score"] and [s["score"] for s in again["sections"]] == \
        [s["score"] for s in full["sections"]]
    heavier_sentences = {**TEST_CONFIG, "weights": {**TEST_CONFIG["weights"], "sentence_len": 3.0}}
    monkeypatch.setattr(score, "config", lambda lang: heavier_sentences)
    assert score.rescore(full, "en")["score"] != full["score"]  # a new calibration changes the score


# ---- reader model ----

def _book(score_, n98=5000, dims=None, lang="en"):
    coverage = {str(n): min(1.0, 0.8 + 0.18 * math.log(n / 1000) / math.log(n98 / 1000)) for n in score.COVERAGE_SIZES}
    return {"lang": lang, "score": score_, "raw": {"n98": n98}, "coverage": coverage,
            "dims": dims or {"vocabulary": score_, "syntax": score_}}


def test_level_from_one_rating():
    library = {"b": _book(60)}
    assert reader.level("en", {"b": {"rating": 50, "date": "2026-01-01"}}, library) == 60
    assert reader.level("en", {"b": {"rating": 70, "date": "2026-01-01"}}, library) == 40  # felt hard -> lower
    assert reader.level("ar", {"b": {"rating": 50, "date": "2026-01-01"}}, library) is None


def test_newer_ratings_count_more():
    library = {"a": _book(40), "b": _book(60)}
    ratings = {"a": {"rating": 50, "date": "2026-01-01"}, "b": {"rating": 50, "date": "2026-06-01"}}
    assert 50 < reader.level("en", ratings, library) < 60


def test_vocabulary_test_gives_a_level_before_any_rating():
    tests = {"en": {"size": 20000, "date": "2026-01-01"}}
    lvl = reader.level("en", {}, {}, tests)
    assert lvl is not None and 0 <= lvl <= 100
    assert reader.level("en", {}, {}, {"en": {"size": 40000, "date": "2026-01-01"}}) > lvl


def test_feel_and_verdict_from_simple_model():
    library = {"b": _book(50)}
    ratings = {"b": {"rating": 50, "date": "2026-01-01"}}
    feel, _ = reader.predicted_feel(_book(60), ratings, library)
    assert feel == 60 and reader.verdict(feel).startswith("slightly harder")
    assert reader.verdict(50) == "comfortable" and reader.verdict(70) == "too hard for now"
    assert reader.verdict(30) == "too easy"
    far, _ = reader.predicted_feel(_book(95), {"b": {"rating": 90, "date": "2026-01-01"}}, {"b": _book(10)})
    assert far == 100  # a feel is a 0-100 rating, never "117"


def test_personal_model_learns_which_dimension_matters():
    # this reader finds long sentences much harder than rare words
    library, ratings = {}, {}
    for i, (vocab, syntax) in enumerate([(20, 20), (80, 20), (20, 80), (80, 80), (50, 30),
                                        (30, 60), (60, 60), (40, 40), (70, 30), (30, 70)]):
        library[f"b{i}"] = _book((vocab + syntax) / 2, dims={"vocabulary": vocab, "syntax": syntax})
        ratings[f"b{i}"] = {"rating": 20 + 0.2 * vocab + 0.6 * syntax, "date": f"2026-01-{i + 10}"}
    c, beta = reader._personal_weights("en", reader._rated("en", ratings, library))
    assert beta["syntax"] > beta["vocabulary"]
    feel_syntax, src = reader.predicted_feel(_book(50, dims={"vocabulary": 20, "syntax": 80}), ratings, library)
    feel_vocab, _ = reader.predicted_feel(_book(50, dims={"vocabulary": 80, "syntax": 20}), ratings, library)
    assert feel_syntax > feel_vocab and src.startswith("personal")


def test_coverage_and_its_inverse_agree():
    book = _book(50, n98=8000)
    known = reader._known_for_coverage(book, 0.95)
    assert reader.coverage_at(book, known) == pytest.approx(0.95, abs=1e-6)


def test_vocab_size_rises_when_hard_books_feel_easy():
    library = {"b": _book(60, n98=8000)}
    easy = reader.vocab_size("en", {"b": {"rating": 20, "date": "2026-01-01"}}, library)
    hard = reader.vocab_size("en", {"b": {"rating": 90, "date": "2026-01-01"}}, library)
    assert easy > hard


# ---- vocabulary test ----

def test_vocab_test_scoring_corrects_for_guessing():
    items = [(f"w{b}{i}", b) for b in range(len(vocabtest.BANDS)) for i in range(4)] + [(f"x{i}", None) for i in range(10)]
    real_only = vocabtest.estimate(items, [b is not None for _, b in items])
    assert real_only == vocabtest.BANDS[-1][1]
    first_three = vocabtest.estimate(items, [b is not None and b < 3 for _, b in items])
    assert first_three == 4000
    # same "yes" answers on real words (3 bands + half of band 4), but one also says yes to made-up words
    honest_answers = [b is not None and (b < 3 or (b == 3 and w[-1] in "01")) for w, b in items]
    honest = vocabtest.estimate(items, honest_answers)
    guesser = vocabtest.estimate(items, [a or (b is None and w < "x5") for a, (w, b) in zip(honest_answers, items)])
    assert honest == 6000 and guesser < honest


# ---- command line, end to end ----

def test_cli_flow(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(cli, "DATA", tmp_path)
    monkeypatch.setattr(cli, "LIBRARY", tmp_path / "library.db")
    monkeypatch.setattr(cli, "RATINGS", tmp_path / "ratings.json")
    monkeypatch.setattr(cli, "TESTS", tmp_path / "tests.json")
    easy, hard = tmp_path / "easy.txt", tmp_path / "hard.txt"
    easy.write_text(EASY)
    hard.write_text(HARD + EASY)
    cli.main(["finished", str(easy), "50"])
    cli.main(["check", str(hard)])
    out = capsys.readouterr().out
    assert "Your English level is now" in out and "Verdict:" in out
    assert json.loads((tmp_path / "ratings.json").read_text())[str(easy.resolve())]["rating"] == 50
    with pytest.raises(SystemExit):
        cli.main(["finished", str(easy), "150"])


# ---- calibration ----

def test_calibration_keeps_research_direction_when_corpus_disagrees():
    from book_difficulty import calibrate
    # in this made-up corpus, more surprise (bits) goes with *easier* texts, as in BAREC
    rows = [({"bits": 12 - i * 0.05, "sentence_len": 5 + i * 0.1}, float(i)) for i in range(100)]
    anchors = calibrate._anchors("ar", rows)
    lo, hi = anchors["bits"]
    assert lo < hi                                   # still: more surprise = harder
    assert "bits" in anchors["_conflicts"] and "sentence_len" not in anchors["_conflicts"]


def test_every_dimension_keeps_a_minimum_weight():
    import numpy as np

    from book_difficulty import calibrate
    rng = np.random.default_rng(0)
    X = rng.normal(size=(300, 4))
    y = X[:, 0] - 0.5 * X[:, 1]  # the last two dimensions predict nothing, the second runs backwards
    w = calibrate._floored_weights(X, y)
    assert w.sum() == pytest.approx(1) and (w >= calibrate.MIN_WEIGHT - 1e-6).all()
    assert w[0] == max(w)


def test_benchmark_compares_only_within_a_science():
    from book_difficulty import benchmark
    truth = [1, 2, 1, 2]
    groups = ["nahw", "nahw", "fiqh", "fiqh"]
    right = [10, 20, 50, 60]   # each science in the right order, though fiqh scores above nahw overall
    assert benchmark.pair_accuracy(right, truth, groups) == 1.0
    assert benchmark.pair_accuracy(right, truth) == 0.75  # across sciences, nahw step 2 vs fiqh step 1 looks wrong
    assert benchmark.pair_accuracy([10, 10, 50, 40], truth, groups) == 0.25  # a tie counts half


def test_titles_drop_download_clutter():
    for name, clean in [("813 - Maurice Leblanc", "813 - Maurice Leblanc"),  # a title that starts with a number stays whole
                        ("A Novel (Jane Doe)(2016) (Z-Library) (1)", "A Novel (Jane Doe)(2016)"),
                        ("Jane Doe - An Essay (2011, Some Press) - libgen.li", "Jane Doe - An Essay (2011, Some Press)"),
                        ("An_Old_Classic_Some_Library_Edition", "An Old Classic Some Library Edition"),
                        ("A Memoir (Jane Doe)(—) (Z-Library)", "A Memoir (Jane Doe)"),
                        ("A History (Jane Doe) (z-library.sk, 1lib.sk, z-lib.sk)", "A History (Jane Doe)")]:
        assert cli._title({"name": name}) == clean


def test_store_round_trips_books_and_sections(tmp_path):
    en = {"path": "/b/en.epub", "name": "En", "lang": "en", "stamp": "v6:1:2", "calibration": "abc", "score": 41.5,
          "dims": {"vocabulary": 40.0, "word_load": 55.5}, "raw": {"words": 1200, "bits": 7.25},
          "coverage": {"1000": 0.8, "100000": 0.99},
          "sections": [{"title": "One", "words": 600, "raw": {"words": 600, "bits": 7.0}, "score": 40.0},
                       {"title": "Two", "words": 600, "raw": {"words": 600}, "score": 43.0}]}
    ar = {**en, "path": "/b/ar.epub", "lang": "ar", "dims": {"tashkeel": 90.0}, "raw": {"words": 50, "voweled": 0.1},
          "sections": []}
    db = tmp_path / "library.db"
    store.save_all(db, [en, ar])
    assert store.load(db) == {en["path"]: en, ar["path"]: ar}  # English gets no Arabic keys and vice versa
    store.save(db, {**en, "score": 50.0, "raw": {"words": 1200}, "sections": en["sections"][:1]})
    again = store.load(db)[en["path"]]
    assert again["score"] == 50.0 and again["raw"] == {"words": 1200} and len(again["sections"]) == 1
    import sqlite3
    with sqlite3.connect(db) as con:  # a column added by catalogs.py survives re-scoring the book
        con.execute("ALTER TABLE books ADD COLUMN genres TEXT")
        con.execute("UPDATE books SET genres = 'fiction' WHERE path = ?", (en["path"],))
    store.save(db, en)
    assert store.load(db)[en["path"]]["genres"] == "fiction"
    se = {**ar, "path": "https://example.org/se-book", "link": "https://example.org/se-book"}
    store.save(db, se, "standard-ebooks")  # one file, but each source loads on its own
    assert store.load(db, "standard-ebooks") == {se["path"]: se} and se["path"] not in store.load(db)


def test_store_moves_an_old_json_library_in(tmp_path):
    book = {"path": "/b/x.txt", "name": "X", "lang": "en", "stamp": "s", "calibration": "c", "score": 1.0,
            "dims": {}, "raw": {"words": 10}, "coverage": {}, "sections": []}
    (tmp_path / "library.json").write_text(json.dumps({book["path"]: book}))
    assert store.load(tmp_path / "library.db") == {book["path"]: book}


def test_catalog_matching_reads_messy_file_names():
    from book_difficulty import catalogs
    assert catalogs._from_name({"name": "A Quiet Novel (Jane Doe) (Z-Library)"}) == ("A Quiet Novel", "Jane Doe")
    assert catalogs._from_name({"name": "Doe, Jane (An Essay on Doors (essay) v3.0)(—) (Z-Library)"}) == \
        ("An Essay on Doors", "Doe, Jane")
    assert catalogs._from_name({"name": "Pride and Prejudice - Jane Austen"}) == ("Pride and Prejudice", "Jane Austen")
    assert catalogs._main_title("The Shadow of the Wind (The Cemetery of Forgotten Books, #1)") == "shadow of the wind"
    assert catalogs._main_title("Alice's Adventures in Wonderland") == catalogs._main_title("Alice’s Adventures in Wonderland")
    gutenberg = catalogs._surnames("Dostoyevsky, Fyodor, 1821-1881")
    assert catalogs._same_author(gutenberg, catalogs._surnames("Fyodor Dostoevsky, Richard Pevear"))
    assert catalogs._genre_labels(["fiction"], ["Category: Novels"], ["fiction", "classics"]) == "fiction; novels; classics"


def test_level_estimates_rise_with_sentence_length_and_rare_words():
    from book_difficulty import levels
    if not levels.MODEL.exists():
        pytest.skip("levels.json not fitted")
    easy = {"sentence_len": 8, "zipf_cont": -5.5, "poly_3syl": 0.03, "aoa": 5.0, "words": 20000}
    hard = {"sentence_len": 30, "zipf_cont": -4.0, "poly_3syl": 0.12, "aoa": 8.0, "words": 200000}
    e, h = levels.estimate(easy), levels.estimate(hard)
    assert e["lexile_est"] < h["lexile_est"] and e["atos_est"] < h["atos_est"]
    assert levels.estimate(hard, "ar") == {}
