"""Settings and prices in one place (like a config.ts in a web app)."""

import os

# Cheapest text model on OpenAI's pricing page in Dec 2026. Override with OPENAI_MODEL.
DEFAULT_MODEL = "gpt-6-luna"

# USD per 1 MILLION tokens: (input, output). Prices change: check
# https://developers.openai.com/api/docs/pricing before trusting these.
# We use the higher of the two prices we saw on OpenAI's pages so estimates err on the safe side.
PRICES_PER_MILLION: dict[str, tuple[float, float]] = {
    "gpt-6-luna": (0.10, 0.50),
    "gpt-6.1-terra": (0.50, 2.50),
    "gpt-6.2-sol": (1.00, 5.00),
    "fake-model": (0.0, 0.0),  # the DRY_RUN model is free
}

# How much text one model call may see. The model allows far more (about 1M tokens),
# but smaller pieces are cheaper per retry, faster, and avoid "lost in the middle".
DEFAULT_CHUNK_TOKENS = 3_000
DEFAULT_OVERLAP_TOKENS = 150
# Below this size we send the whole document in one call ("stuff" strategy).
STUFF_LIMIT_TOKENS = 6_000


def model_name() -> str:
    if dry_run():
        return "fake-model"
    return os.getenv("OPENAI_MODEL", DEFAULT_MODEL)


def dry_run() -> bool:
    """True when we should use the fake model (no key, or BRIEFME_DRY_RUN=1)."""
    return os.getenv("BRIEFME_DRY_RUN") == "1" or not os.getenv("OPENAI_API_KEY")


def cost_usd(model: str, input_tokens: int, output_tokens: int) -> float:
    """Dollars for one call: tokens / 1M * price, input and output priced separately."""
    if model not in PRICES_PER_MILLION:
        raise KeyError(f"No price for {model!r}. Add it to PRICES_PER_MILLION in config.py.")
    p_in, p_out = PRICES_PER_MILLION[model]
    return input_tokens / 1_000_000 * p_in + output_tokens / 1_000_000 * p_out
