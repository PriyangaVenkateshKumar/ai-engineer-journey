"""Tests for AskCLI. No API key and no network needed: we fake the OpenAI client."""

from types import SimpleNamespace  # quick throwaway object, like {a: 1} in JS

import pytest

from askcli.ask import ask
from askcli.pricing import cost_usd
from askcli.tokens import count_tokens


# ---------- pricing ----------
def test_cost_for_one_million_tokens_each_way():
    # 1M input at $0.15 + 1M output at $0.60 = $0.75
    assert cost_usd("gpt-4o-mini", 1_000_000, 1_000_000) == pytest.approx(0.75)


def test_typical_question_costs_a_tiny_fraction_of_a_cent():
    cost = cost_usd("gpt-4o-mini", 40, 120)
    assert cost < 0.0001  # less than a hundredth of a cent


def test_unknown_model_raises():
    with pytest.raises(KeyError):
        cost_usd("gpt-imaginary", 10, 10)


# ---------- tokens ----------
def test_count_tokens_uses_the_encoder():
    fake_encode = lambda text: list(range(len(text.split())))  # 1 "token" per word
    assert count_tokens("tokens are not words", fake_encode) == 4


# ---------- ask() with a fake client ----------
class FakeResponses:
    """Pretends to be client.responses. Records what we sent."""

    def __init__(self):
        self.last_kwargs = None

    def create(self, **kwargs):
        self.last_kwargs = kwargs
        return SimpleNamespace(
            output_text="Kubernetes is a robot that keeps your apps running.",
            usage=SimpleNamespace(input_tokens=30, output_tokens=12),
        )


def test_ask_returns_text_tokens_and_cost():
    fake_client = SimpleNamespace(responses=FakeResponses())
    answer = ask("Explain Kubernetes to a 5 year old", fake_client, model="gpt-4o-mini")

    assert "Kubernetes" in answer.text
    assert answer.input_tokens == 30 and answer.output_tokens == 12
    assert answer.cost == pytest.approx(cost_usd("gpt-4o-mini", 30, 12))
    # We sent the question and capped the output:
    assert fake_client.responses.last_kwargs["input"] == "Explain Kubernetes to a 5 year old"
    assert fake_client.responses.last_kwargs["max_output_tokens"] == 300


# ---------- real tokenizer (skipped if tiktoken can't download its vocabulary) ----------
def test_real_tokenizer_counts_tokens_not_words():
    tiktoken = pytest.importorskip("tiktoken")
    try:
        enc = tiktoken.get_encoding("o200k_base")
    except Exception:
        pytest.skip("tiktoken vocabulary not downloadable (offline?)")
    n = count_tokens("Unbelievably, tokenization isn't word-splitting!", enc.encode)
    assert n > 5  # more tokens than words: long/rare words split into pieces
