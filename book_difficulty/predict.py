"""How predictable the text is to a language model, in bits of surprise per word.

Dense ideas, rare phrasing, idioms and archaic style all raise it (research-google.md, section 1.6).
Measured per *word*, not per model token: per token, long jargon looks easy because the model
guesses "-ological" once it has seen "phenomen-".
"""
import math
import warnings
from functools import cache

# English: Pythia-410M (trained on The Pile, which includes Project Gutenberg and other books). Against distilgpt2,
# Pythia, SmolLM2-360M, Qwen2.5-0.5B and OLMo-2-1B it was the only one at least as good on every benchmark set, and
# best on CLEAR; distilgpt2 (web text) found plain children's stories surprising (results/benchmark/lm-comparison/).
MODELS = {"en": "EleutherAI/pythia-410m", "ar": "aubmindlab/aragpt2-base"}
WINDOW_WORDS = 150   # words per scored passage
MAX_WINDOWS = 60     # passages per book, spread evenly; enough for a stable average in ~20 s
MAX_TOKENS = 512


@cache
def _model(lang: str):
    import torch
    from transformers import AutoModelForCausalLM, AutoTokenizer
    from transformers.utils import logging
    logging.set_verbosity_error()
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        tok = AutoTokenizer.from_pretrained(MODELS[lang])
        # half precision on the GPU: ~0.8 GB per worker instead of 1.6 GB, so parallel workers fit
        dtype = torch.float16 if device().type == "cuda" else torch.float32
        model = AutoModelForCausalLM.from_pretrained(MODELS[lang], torch_dtype=dtype).eval().to(device())
    torch.set_grad_enabled(False)
    return tok, model


@cache
def device():
    """The GPU when there is one (the language model, sentence splitter and Arabic parser use it)."""
    import torch
    return torch.device("cuda" if torch.cuda.is_available() else "cpu")


def bits_per_word(text: str, lang: str) -> float:
    tok, model = _model(lang)
    ids = tok(text, return_tensors="pt").input_ids[:, :MAX_TOKENS]
    if ids.shape[1] < 2:
        return float("nan")
    kept_text = tok.decode(ids[0]) if ids.shape[1] == MAX_TOKENS else text
    ids = ids.to(device())
    loss = model(ids, labels=ids).loss.float().item()  # mean nats per predicted token
    return loss * (ids.shape[1] - 1) / max(1, len(kept_text.split())) / math.log(2)


def add_surprisal(sents: list[dict], lang: str) -> None:
    """Set s["bits"] on the sentences of an evenly spread sample of passages (others stay unset)."""
    windows, cur, words = [], [], 0
    for s in sents:
        if cur and (s["ch"] != cur[-1]["ch"] or words >= WINDOW_WORDS):
            windows.append(cur)
            cur, words = [], 0
        cur.append(s)
        words += s["n"]
    if cur:
        windows.append(cur)
    step = max(1, len(windows) // MAX_WINDOWS)
    for w in windows[::step][:MAX_WINDOWS]:
        bits = bits_per_word(" ".join(s["text"] for s in w), lang)
        if not math.isnan(bits):
            for s in w:
                s["bits"] = bits
