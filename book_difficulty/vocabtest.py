"""Yes/no vocabulary test: estimates how many words you know, to give a level before any rating.

Same idea as LexTALE (English) and LexArabic: real words from frequency bands mixed with made-up words;
saying "yes" to made-up words is subtracted as guessing. Bands follow wordfreq's frequency ranks, the
same ranks the book scorer uses, so the result plugs straight into coverage estimates.
"""
import random
from collections import Counter, defaultdict
from functools import cache

BANDS = [(1, 1000), (1001, 2000), (2001, 4000), (4001, 8000), (8001, 16000), (16001, 32000), (32001, 64000)]
PER_BAND = 8
NONWORDS = 20


@cache
def _top(lang: str) -> list[str]:
    from wordfreq import top_n_list
    return top_n_list(lang, BANDS[-1][1])


def _is_test_word(word: str, lang: str) -> bool:
    """Base forms of content words only: no names, no function words, no inflected or clitic forms."""
    if len(word) < 3:
        return False
    if lang == "en":
        if not (word.isascii() and word.isalpha() and word.islower()):
            return False
        from .english import _nlp, prevalence_norms
        if word not in prevalence_norms():
            return False
        tok = _nlp()(word)[0]
        return tok.pos_ in {"NOUN", "VERB", "ADJ", "ADV"} and not tok.is_stop and not tok.ent_type_ and tok.lemma_.lower() == word
    from .arabic import ARABIC_WORD, _tools
    if not ARABIC_WORD.fullmatch(word):
        return False
    analyses = _tools()[1].analyze(word)
    return any(a.get("pos") in {"noun", "verb", "adj"} and all(a.get(k, "0") in ("0", "na")
               for k in ("prc3", "prc2", "prc1", "prc0", "enc0")) for a in analyses)


def _real_words(lang: str, rng: random.Random) -> list[tuple[str, int]]:
    top, picked = _top(lang), []
    for band, (lo, hi) in enumerate(BANDS):
        pool = top[lo - 1:hi]  # a copy, so shuffling leaves the cached list alone
        rng.shuffle(pool)
        for w in pool:
            if _is_test_word(w, lang):
                picked.append((w, band))
                if sum(b == band for _, b in picked) == PER_BAND:
                    break
    return picked


def _nonwords(lang: str, rng: random.Random) -> list[str]:
    """Pronounceable made-up words: letter trigrams of common words, checked to be no real word."""
    from wordfreq import zipf_frequency
    seeds = [w for w in _top(lang)[:20000] if len(w) >= 4 and w.isalpha()]
    nxt = defaultdict(Counter)
    for w in seeds:
        padded = "^^" + w + "$"
        for i in range(len(padded) - 2):
            nxt[padded[i:i + 2]][padded[i + 2]] += 1
    lo, hi = (5, 9) if lang == "en" else (3, 7)
    out = set()
    while len(out) < NONWORDS:
        word, state = "", "^^"
        while True:
            options = nxt[state]
            ch = rng.choices(list(options), weights=list(options.values()))[0]
            if ch == "$":
                break
            word += ch
            state = state[1] + ch
        if not lo <= len(word) <= hi:
            continue
        if zipf_frequency(word, lang) > 0:
            continue
        if lang == "ar":
            from .arabic import _tools
            if _tools()[1].analyze(word):
                continue
        out.add(word)
    return sorted(out)


def make_items(lang: str, seed: int | None = None) -> list[tuple[str, int | None]]:
    """[(word, band index or None for a made-up word)] in random order."""
    rng = random.Random(seed)
    items = _real_words(lang, rng) + [(w, None) for w in _nonwords(lang, rng)]
    rng.shuffle(items)
    return items


def estimate(items: list[tuple[str, int | None]], answers: list[bool]) -> float:
    """Known-word count: per band, the hit rate corrected for guessing, times the band's size."""
    fake = [a for (_, b), a in zip(items, answers) if b is None]
    false_alarm = sum(fake) / len(fake) if fake else 0.0
    total = 0.0
    for i, (lo, hi) in enumerate(BANDS):
        band = [a for (_, b), a in zip(items, answers) if b == i]
        if not band or false_alarm >= 1:
            continue
        hit = sum(band) / len(band)
        total += max(0.0, (hit - false_alarm) / (1 - false_alarm)) * (hi - lo + 1)
    return max(total, 100.0)


def run(lang: str) -> float | None:
    items = make_items(lang)
    print(f"{len(items)} words. Answer y if you know the word (could explain it), n if not.")
    print("Some are made up; saying yes to those lowers your score. q to stop.\n")
    answers = []
    for i, (word, _) in enumerate(items, 1):
        while True:
            a = input(f"[{i}/{len(items)}] {word}  y/n? ").strip().lower()
            if a in ("y", "n", "q"):
                break
        if a == "q":
            return None
        answers.append(a == "y")
    return estimate(items, answers)
