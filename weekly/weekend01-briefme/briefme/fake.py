"""A fake OpenAI client for DRY_RUN mode and tests: no key, no network, no cost.

It "summarizes" by picking the first sentence of each paragraph. That is a crude
EXTRACTIVE summary (copying real sentences), unlike an LLM's ABSTRACTIVE summary
(writing new sentences). Handy contrast for Day 1!

It mimics just enough of the real SDK shape: client.responses.create(...) and
client.responses.parse(...), including stream=True events.
"""

import re
import typing
from types import SimpleNamespace

from pydantic import BaseModel

from briefme.tokens import approx_encode

SKIP_PREFIXES = ("This is part", "Below are", "Here is", "Update the summary", "Summarize")


def fake_summary(text: str, max_bullets: int = 5) -> list[str]:
    text = re.sub(r"</?[a-z_]+[^>]*>", "\n\n", text)  # drop <document>, <part n=1> ... tags
    picks: list[str] = []
    for para in re.split(r"\n\s*\n", text):
        para = para.strip()
        if not para:
            continue
        bullets = [ln.strip()[2:] for ln in para.splitlines() if ln.strip().startswith("- ")]
        if bullets:  # already a bullet list (a partial summary): keep its bullets
            picks.extend(bullets)
            continue
        first = re.split(r"(?<=[.!?])\s+", para)[0].strip()
        if not first.startswith(SKIP_PREFIXES):
            picks.append(first[:200])
    seen, out = set(), []
    for p in picks:  # de-duplicate while keeping order
        if p.lower() not in seen:
            seen.add(p.lower())
            out.append(p)
    return out[:max_bullets] or ["(empty document)"]


def _usage(prompt: str, output: str):
    return SimpleNamespace(input_tokens=len(approx_encode(prompt)), output_tokens=len(approx_encode(output)))


def fake_instance(schema: type[BaseModel], bullets: list[str]) -> BaseModel:
    """Fill any simple Pydantic model with plausible values (str, int, float, list[str], nested lists)."""
    values = {}
    for name, field in schema.model_fields.items():
        ann = field.annotation
        origin = typing.get_origin(ann)
        if ann is str:
            values[name] = bullets[0]
        elif ann is int:
            values[name] = 4
        elif ann is float:
            values[name] = 0.8
        elif ann is bool:
            values[name] = True
        elif origin is list and typing.get_args(ann)[0] is str:
            values[name] = bullets if name == "key_points" else []  # the fake can't find decisions etc.
        elif origin is list:
            values[name] = []
        elif origin is typing.Literal:
            values[name] = typing.get_args(ann)[0]
        else:
            values[name] = field.default if field.default is not None else None
    return schema.model_validate(values)


class FakeResponses:
    def __init__(self):
        self.calls: list[dict] = []  # every request we received, so tests can inspect them

    def create(self, *, model, instructions="", input="", max_output_tokens=800, stream=False, **_):
        self.calls.append({"model": model, "instructions": instructions, "input": input, "stream": stream})
        text = "\n".join(f"- {b}" for b in fake_summary(input))
        usage = _usage(instructions + input, text)
        if not stream:
            return SimpleNamespace(output_text=text, usage=usage)

        def events():  # what the real SDK yields with stream=True
            for word in re.findall(r"\S+\s*", text):
                yield SimpleNamespace(type="response.output_text.delta", delta=word)
            yield SimpleNamespace(type="response.completed", response=SimpleNamespace(usage=usage))

        return events()

    def parse(self, *, model, instructions="", input="", text_format, max_output_tokens=1200, **_):
        self.calls.append({"model": model, "instructions": instructions, "input": input, "schema": text_format.__name__})
        obj = fake_instance(text_format, fake_summary(input, max_bullets=6))
        return SimpleNamespace(output_parsed=obj, usage=_usage(instructions + input, obj.model_dump_json()))


class FakeClient:
    def __init__(self):
        self.responses = FakeResponses()
