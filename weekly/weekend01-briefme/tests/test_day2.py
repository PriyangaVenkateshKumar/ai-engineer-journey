"""Day 2 tests: structured output, streaming, cache, evals, API. All offline."""

import json
from pathlib import Path

from fastapi.testclient import TestClient

from briefme.api import app, get_llm
from briefme.cache import DiskCache, MemoryCache, make_key
from briefme.evaluate import compression_ratio, coverage, judge, run_golden_set, unsupported_numbers
from briefme.fake import FakeClient
from briefme.llm import LLM
from briefme.structured import Brief, brief_to_markdown, structured_brief
from briefme.summarize import summarize, summarize_stream

DATA = Path(__file__).parent.parent / "data"
STANDUP = (DATA / "standup.txt").read_text()


# ---------- structured output ----------
def test_structured_brief_returns_a_validated_object():
    client = FakeClient()
    b = structured_brief(STANDUP, LLM(client=client))
    assert isinstance(b, Brief) and b.title and b.key_points
    assert client.responses.calls[0]["schema"] == "Brief"
    assert brief_to_markdown(b).startswith("# ")


# ---------- streaming ----------
def test_stream_yields_progress_deltas_then_done():
    events = list(summarize_stream(STANDUP, LLM(client=FakeClient())))
    kinds = [e["type"] for e in events]
    assert kinds[0] == "progress" and kinds[-1] == "done" and "delta" in kinds
    text = "".join(e["text"] for e in events if e["type"] == "delta")
    assert text.startswith("- ")
    assert events[-1]["usage"]["calls"] == 1


def test_stream_long_doc_maps_first():
    text = (DATA / "postmortem.txt").read_text() * 4  # ~9k tokens: over the stuff limit
    events = list(summarize_stream(text, LLM(client=FakeClient()), chunk_tokens=1500))
    assert events[0]["message"].endswith("map_reduce")
    assert events[-1]["usage"]["calls"] > 2


# ---------- cache ----------
def test_cache_makes_the_second_identical_call_free():
    client = FakeClient()
    llm = LLM(client=client, cache=MemoryCache())
    a = summarize(STANDUP, llm, strategy="stuff").summary
    b = summarize(STANDUP, llm, strategy="stuff").summary
    assert a == b and len(client.responses.calls) == 1 and llm.meter.cache_hits == 1


def test_cache_key_changes_with_any_input():
    assert make_key(a=1, b=2) == make_key(b=2, a=1)
    assert make_key(a=1) != make_key(a=2)


def test_disk_cache_round_trip(tmp_path):
    c = DiskCache(tmp_path)
    c.set("k", "value")
    assert c.get("k") == "value" and c.get("missing") is None


# ---------- evaluation ----------
def test_unsupported_numbers_catches_invented_figures():
    src = "Revenue grew 12% to $4,500 in Q3."
    assert unsupported_numbers(src, "Revenue grew 12% to $4500.") == []
    assert unsupported_numbers(src, "Revenue grew 15%.") == ["15%"]


def test_coverage_supports_synonyms():
    assert coverage("The third quarter was strong", ["Q3|third quarter", "profit"]) == 0.5


def test_compression_ratio_is_small_for_a_real_summary():
    assert compression_ratio(STANDUP, "Android fix ships Friday.") < 0.05


def test_judge_returns_scores_in_range():
    v = judge(STANDUP, "Android fix ships Friday.", LLM(client=FakeClient()))
    assert 1 <= v.faithfulness <= 5


def test_golden_set_runs_end_to_end():
    llm = LLM(client=FakeClient())
    rows = run_golden_set(DATA / "golden.jsonl", lambda s: summarize(s, llm).summary)
    assert {r["id"] for r in rows} == {"standup", "postmortem", "injection"}
    assert all(0 <= r["coverage"] <= 1 for r in rows)


# ---------- API ----------
def _client():
    app.dependency_overrides[get_llm] = lambda: LLM(client=FakeClient())
    return TestClient(app)


def test_healthz():
    assert _client().get("/healthz").json()["ok"] is True


def test_summarize_endpoint():
    r = _client().post("/api/summarize", json={"text": STANDUP, "style": "tldr"})
    assert r.status_code == 200
    body = r.json()
    assert body["strategy"] == "stuff" and body["summary"] and body["usage"]["calls"] == 1


def test_validation_rejects_empty_text_and_bad_style():
    c = _client()
    assert c.post("/api/summarize", json={"text": ""}).status_code == 422
    assert c.post("/api/summarize", json={"text": "hi", "style": "sonnet"}).status_code == 422


def test_stream_endpoint_speaks_sse():
    r = _client().post("/api/summarize/stream", json={"text": STANDUP})
    assert r.headers["content-type"].startswith("text/event-stream")
    events = [json.loads(line[6:]) for line in r.text.split("\n\n") if line.startswith("data: ")]
    assert events[-1]["type"] == "done"


def test_brief_endpoint_and_home_page():
    c = _client()
    assert c.post("/api/brief", json={"text": STANDUP}).json()["key_points"]
    assert "BriefMe" in c.get("/").text
