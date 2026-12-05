"""Count tokens locally, before sending anything.

Day 1 concept: a model reads TOKENS (word pieces), not words or characters.
Rule of thumb for English: 1 token ~ 4 characters ~ 0.75 words.
"""

from functools import lru_cache
from typing import Callable

Encoder = Callable[[str], list[int]]  # "a function from str to a list of ints"


@lru_cache(maxsize=1)  # memoize: build the tokenizer once, like a module-level singleton
def get_encoder() -> Encoder:
    """Return tiktoken's o200k_base encoder, or a rough fallback when offline.

    tiktoken downloads its vocabulary file on first use. If that fails (no internet,
    corporate proxy), we fall back to the 4-characters-per-token rule so the app still works.
    """
    try:
        import tiktoken

        return tiktoken.get_encoding("o200k_base").encode  # vocabulary used by current OpenAI models
    except Exception:
        return approx_encode


def approx_encode(text: str) -> list[int]:
    """Fake tokenizer: one 'token' per 4 characters. Good enough for budgeting."""
    return [0] * max(1, (len(text) + 3) // 4) if text else []


def count_tokens(text: str, encode: Encoder | None = None) -> int:
    return len((encode or get_encoder())(text))
