"""Count tokens locally, BEFORE sending a request (so you can refuse huge prompts)."""

from typing import Callable

# A type alias: "a function that takes str and returns list[int]".
# TS equivalent: type Encoder = (text: string) => number[]
Encoder = Callable[[str], list[int]]


def get_encoder(model: str) -> Encoder:
    """Return the tokenizer's encode function for a model.

    The import is inside the function so tests can run without tiktoken's
    vocabulary download (it fetches a file from the internet the first time).
    """
    import tiktoken

    try:
        enc = tiktoken.encoding_for_model(model)
    except KeyError:
        # Newer models all use the o200k_base vocabulary; fall back to it.
        enc = tiktoken.get_encoding("o200k_base")
    return enc.encode


def count_tokens(text: str, encode: Encoder) -> int:
    """How many tokens is this text? (Not words, not characters: tokens.)"""
    return len(encode(text))
