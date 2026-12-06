"""Arabic sentence boundaries without relying on punctuation.

Arabic marks many sentence ends with no punctuation at all (39% of boundaries in the ARASEG corpus, 88% in
poetry), and classical books are often unpunctuated or set one half-verse per line, so splitting at full
stops and line breaks gives sentence lengths that reflect layout, not syntax. This runs ARASEG's fine-tuned
CAMeLBERT (Elkholy, Elmadani, Habash & Alhafni, EMNLP Findings 2026; MIT licence), which labels each word
as a sentence end or not, using punctuation where there is some but not line breaks. The inference below
follows araseg/camelbert/model.py: each word's label sits on its last subtoken; long texts are cut into
512-token windows that overlap by STRIDE tokens, and overlapping logits are averaged.
"""
import re
from functools import cache

import numpy as np

from .predict import device

MODEL = "MBZUAI/sentseg-camelbert-NP"  # trained with punctuation kept and paragraph breaks removed
MAX_LENGTH = 512
STRIDE = 64
BATCH = 16
# ARASEG's WordPiece vocab is unvoweled; diacritics turn tokens into [UNK], so strip them before inference.
DIACRITICS = re.compile(r"[\u064b-\u065f\u0670\u0640]")


@cache
def _model():
    import warnings

    import torch
    from transformers import AutoModelForTokenClassification, AutoTokenizer
    from transformers.utils import logging
    logging.set_verbosity_error()
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        tok = AutoTokenizer.from_pretrained(MODEL)
        model = AutoModelForTokenClassification.from_pretrained(MODEL).eval().to(device())
    torch.set_grad_enabled(False)
    return tok, model


def sentence_ends(words: list[str]) -> list[bool]:
    """For each word, whether a sentence ends after it."""
    import torch
    if not words:
        return []
    tok, model = _model()
    enc = tok(words, is_split_into_words=True, add_special_tokens=False)
    ids, word_ids = enc["input_ids"], enc.word_ids()
    inner = MAX_LENGTH - 2
    windows, start = [], 0
    while start < len(ids):
        end = min(start + inner, len(ids))
        windows.append((start, end))
        if end == len(ids):
            break
        start += inner - STRIDE
    sums = np.zeros((len(ids), model.config.num_labels), np.float32)
    counts = np.zeros(len(ids), np.float32)
    with torch.inference_mode():
        for b in range(0, len(windows), BATCH):
            batch = windows[b:b + BATCH]
            seqs = [[tok.cls_token_id] + ids[s:e] + [tok.sep_token_id] for s, e in batch]
            width = max(len(x) for x in seqs)
            mask = [[1] * len(x) + [0] * (width - len(x)) for x in seqs]
            seqs = [x + [tok.pad_token_id] * (width - len(x)) for x in seqs]
            logits = model(input_ids=torch.tensor(seqs, device=device()),
                           attention_mask=torch.tensor(mask, device=device())).logits.float().cpu().numpy()
            for (s, e), lg in zip(batch, logits):
                sums[s:e] += lg[1:1 + e - s]
                counts[s:e] += 1
    token_logits = sums / np.maximum(counts, 1)[:, None]
    last = {w: t for t, w in enumerate(word_ids) if w is not None}  # word -> its last subtoken
    ends = [False] * len(words)
    for w, t in last.items():
        ends[w] = bool(token_logits[t].argmax() == 1)
    ends[-1] = True
    return ends


def split(text: str) -> list[list[str]]:
    """The text's words, grouped into sentences (preserving original diacritics)."""
    raw_words = text.split()
    bare_words = [DIACRITICS.sub("", w).replace("ٱ", "ا") or w for w in raw_words]
    out, cur = [], []
    for word, end in zip(raw_words, sentence_ends(bare_words)):
        cur.append(word)
        if end:
            out.append(cur)
            cur = []
    return out
