"""Turn token counts into dollars.

Think of this as the 'billing' module of a metered API.
Prices are USD per 1 MILLION tokens. They change, so check
https://openai.com/api/pricing before trusting them.
"""

# dict ≈ a JS object literal. Keys are model names, values are (input_price, output_price).
PRICES_PER_MILLION: dict[str, tuple[float, float]] = {
    "gpt-4o-mini": (0.15, 0.60),
    "gpt-4.1-nano": (0.10, 0.40),
    "gpt-4.1-mini": (0.40, 1.60),
    "gpt-5-nano": (0.05, 0.40),
    "gpt-5-mini": (0.25, 2.00),
}


def cost_usd(model: str, input_tokens: int, output_tokens: int) -> float:
    """Return the dollar cost of one call.

    Formula: tokens / 1,000,000 * price_per_million, for input and output separately.
    Output tokens are usually 4-8x pricier than input tokens: the model has to
    *generate* them one at a time, which is the expensive part.
    """
    if model not in PRICES_PER_MILLION:
        # Raising is like `throw new Error(...)` in JS.
        raise KeyError(f"No price for model {model!r}. Add it to PRICES_PER_MILLION.")
    in_price, out_price = PRICES_PER_MILLION[model]  # tuple unpacking ≈ array destructuring
    return input_tokens / 1_000_000 * in_price + output_tokens / 1_000_000 * out_price
