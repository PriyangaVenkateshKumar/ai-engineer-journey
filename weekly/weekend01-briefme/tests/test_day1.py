"""Day 1 tests: tokens, cost, prompts, chunking, strategies. All offline."""

from pathlib import Path

import pytest

from briefme import config, prompts
from briefme.chunking import chunk_text, split_paragraphs
from briefme.fake import FakeClient, fake_summary
from briefme.llm import LLM
from briefme.summarize import choose_strategy, estimate, summarize
from briefme.tokens import approx_encode, count_tokens

DATA = Path(__file__).parent.parent / "data"
WORDS = lambda t: list(range(len(t.split())))  # a fake tokenizer: 1 token per word, easy to reason about


# ---------- tokens and cost ----------
def test_approx_tokenizer_is_about_four_chars_per_token():
    assert len(approx_encode("abcdefgh")) == 2
    assert approx_encode("") == []


def test_cost_formula():
    # 1M in at $0.10 + 1M out at $0.50
    assert config.cost_usd("gpt-6-luna", 1_000_000, 1_000_000) == pytest.approx(0.60)
    with pytest.raises(KeyError):
        config.cost_usd("gpt-imaginary", 1, 1)


# ---------- prompts ----------
def test_system_prompt_has_grounding_and_style():
    p = prompts.system_prompt("bullets", "a CFO", n_bullets=3)
    assert "3 short bullet points" in p and "a CFO" in p and "ONLY information in the text" in p
    with pytest.raises(ValueError):
        prompts.system_prompt("haiku")


def test_document_is_fenced_as_data():
    assert prompts.wrap_document("hi") == "<document>\nhi\n</document>"


# ---------- chunking ----------
def test_split_paragraphs_ignores_blank_runs():
    assert split_paragraphs("a\n\n\n  \nb\n\nc") == ["a", "b", "c"]


def test_every_chunk_fits_the_budget():
    text = "\n\n".join(f"Paragraph {i} " + "word " * 30 for i in range(20))
    chunks = chunk_text(text, max_tokens=100, overlap_tokens=0, encode=WORDS)
    assert len(chunks) > 1
    assert all(c.tokens <= 100 for c in chunks)
    assert [c.index for c in chunks] == list(range(len(chunks)))


def test_overlap_repeats_the_tail_of_the_previous_chunk():
    paras = [f"P{i} " + "x " * 9 for i in range(6)]  # 10 "tokens" each
    chunks = chunk_text("\n\n".join(paras), max_tokens=35, overlap_tokens=12, encode=WORDS)
    # The last paragraph of chunk 0 must reappear at the start of chunk 1.
    last_of_first = chunks[0].text.split("\n\n")[-1]
    assert chunks[1].text.startswith(last_of_first)


def test_giant_paragraph_is_split_by_sentences():
    para = " ".join(f"Sentence number {i} is here." for i in range(50))  # 5 words each
    chunks = chunk_text(para, max_tokens=20, overlap_tokens=0, encode=WORDS)
    assert len(chunks) >= 10 and all(c.tokens <= 20 for c in chunks)


def test_bad_settings_raise():
    with pytest.raises(ValueError):
        chunk_text("x", max_tokens=10, overlap_tokens=10)


# ---------- strategies ----------
def test_auto_picks_stuff_for_short_and_map_reduce_for_long():
    assert choose_strategy(1_000) == "stuff"
    assert choose_strategy(50_000) == "map_reduce"


def test_stuff_makes_exactly_one_call():
    client = FakeClient()
    r = summarize((DATA / "standup.txt").read_text(), LLM(client=client), strategy="stuff")
    assert r.strategy == "stuff" and len(client.responses.calls) == 1
    assert r.summary.startswith("- ")


def test_map_reduce_makes_n_plus_one_calls():
    client = FakeClient()
    text = (DATA / "postmortem.txt").read_text()
    r = summarize(text, LLM(client=client), strategy="map_reduce", chunk_tokens=800, overlap_tokens=50)
    assert r.n_chunks >= 3
    assert len(client.responses.calls) == r.n_chunks + 1  # N maps + 1 reduce
    assert len(r.partials) == r.n_chunks
    assert r.usage["calls"] == r.n_chunks + 1


def test_refine_passes_the_running_summary_forward():
    client = FakeClient()
    text = (DATA / "postmortem.txt").read_text()
    r = summarize(text, LLM(client=client), strategy="refine", chunk_tokens=800, overlap_tokens=50)
    assert len(client.responses.calls) == r.n_chunks
    assert "<summary>" in client.responses.calls[1]["input"]  # step 2 sees step 1's output


def test_empty_text_is_rejected():
    with pytest.raises(ValueError):
        summarize("   ")


def test_estimate_predicts_before_spending():
    e = estimate("word " * 40_000, model="gpt-6-luna", chunk_tokens=3_000)
    assert e["strategy"] == "map_reduce" and e["calls"] > 2 and e["est_cost_usd"] > 0


def test_fake_summary_is_extractive():
    bullets = fake_summary("First idea. More.\n\nSecond idea! Extra.")
    assert bullets == ["First idea.", "Second idea!"]


def test_count_tokens_with_custom_encoder():
    assert count_tokens("a b c", WORDS) == 3
