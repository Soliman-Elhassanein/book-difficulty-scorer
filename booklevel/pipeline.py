"""Chapters of text -> per-sentence facts for the book's language, with language-model surprise added."""
from . import predict, score


def sentences(chapters: list[tuple[str, str]], lang: str) -> list[dict]:
    if lang == "ar":
        from . import arabic as language
    else:
        from . import english as language
    sents = language.sentences(chapters)
    predict.add_surprisal(sents, lang)
    return sents


def score_chapters(chapters: list[tuple[str, str]], lang: str) -> dict:
    return score.score_book(sentences(chapters, lang), lang, [t for t, _ in chapters])
