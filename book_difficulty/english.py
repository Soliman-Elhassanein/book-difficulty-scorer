"""English chapters -> per-sentence facts (see score.py for how they are used)."""
import re
from functools import cache

NAME_ENTS = {"PERSON", "GPE", "LOC", "ORG", "NORP", "FAC", "WORK_OF_ART", "EVENT"}
CONTENT_POS = {"NOUN", "VERB", "ADJ"}
# linking words that spell out how ideas connect (Coh-Metrix "deep cohesion")
CONNECTIVES = {
    "because", "therefore", "however", "although", "though", "since", "thus", "hence", "consequently",
    "moreover", "furthermore", "nevertheless", "nonetheless", "so", "but", "then", "meanwhile", "unless",
    "whereas", "while", "if", "after", "before", "until", "finally", "also", "instead", "otherwise", "yet",
}
CHUNK_CHARS = 50_000   # spaCy needs bounded inputs
MAX_SENT_WORDS = 80    # longer "sentences" are usually tables, lists or broken PDF text
UNKNOWN = 10**6        # rank for a word outside the frequency list


@cache
def _nlp():
    import spacy
    return spacy.load("en_core_web_sm", disable=["textcat"])


@cache
def word_ranks() -> dict[str, int]:
    from wordfreq import top_n_list
    return {w: i + 1 for i, w in enumerate(top_n_list("en", 100_000))}


def _chunks(text: str):
    buf = ""
    for para in re.split(r"\n\s*\n", text):
        para = " ".join(para.split())
        if not para:
            continue
        if len(buf) + len(para) > CHUNK_CHARS and buf:
            yield buf
            buf = ""
        buf += para + "\n\n"
    if buf:
        yield buf


def _depth(sent) -> int:
    deepest = 0
    for tok in sent:
        d, t = 0, tok
        while t.head.i != t.i:  # spaCy makes a new Token object on each access, so compare indexes
            t, d = t.head, d + 1
        deepest = max(deepest, d)
    return deepest


def _is_name(tok) -> bool:
    return tok.pos_ == "PROPN" or tok.ent_type_ in NAME_ENTS


def sentences(chapters: list[tuple[str, str]]) -> list[dict]:
    ranks = word_ranks()
    jobs = [(chunk, ch) for ch, (_, text) in enumerate(chapters) for chunk in _chunks(text)]
    out = []
    for doc, ch in _nlp().pipe(jobs, batch_size=4, as_tuples=True):
        for sent in doc.sents:
            words = [t for t in sent if t.is_alpha]
            if not words or len(words) > MAX_SENT_WORDS:
                continue
            kept = [t for t in words if not _is_name(t)]
            lemmas = [t.lemma_.lower() for t in kept]
            out.append({
                "ch": ch,
                # names swapped for a common one: a language model finds "Queequeg" surprising, a reader doesn't
                "text": "".join(("Tom" if _is_name(t) else t.text) + t.whitespace_ for t in sent),
                "n": len(words),
                "depth": _depth(sent),
                "lemmas": lemmas,
                # wordfreq ranks word forms, and spaCy lemmas are sometimes off ("senses" -> "sens"),
                # so a word counts as common if either its lemma or its written form is
                "ranks": [min(ranks.get(lem, UNKNOWN), ranks.get(t.lower_, UNKNOWN)) for lem, t in zip(lemmas, kept)],
                "content": {lem for lem, t in zip(lemmas, kept) if t.pos_ in CONTENT_POS},
                "conn": sum(t.lower_ in CONNECTIVES for t in words),
            })
    return out
