"""One wrapper around the model: calls, streaming, structured output, cost meter, cache.

Why a wrapper? Same reason you wrap fetch() in an apiClient in React: one place for
auth, timeouts, logging, cost tracking, caching, and one thing to fake in tests.
"""

import os
import time
from dataclasses import dataclass, field
from typing import Iterator, TypeVar

from pydantic import BaseModel

from briefme import config
from briefme.cache import make_key

T = TypeVar("T", bound=BaseModel)


@dataclass
class Meter:
    """Running totals across every call in one job (like a request-scoped metrics object)."""

    calls: int = 0
    cache_hits: int = 0
    input_tokens: int = 0
    output_tokens: int = 0
    cost: float = 0.0
    seconds: float = 0.0
    log: list[dict] = field(default_factory=list)  # one row per call, for the UI/debugging

    def add(self, model: str, step: str, usage, seconds: float) -> None:
        i, o = usage.input_tokens, usage.output_tokens
        c = config.cost_usd(model, i, o)
        self.calls += 1
        self.input_tokens += i
        self.output_tokens += o
        self.cost += c
        self.seconds += seconds
        self.log.append({"step": step, "input_tokens": i, "output_tokens": o, "cost": c, "seconds": round(seconds, 3)})

    def summary(self) -> dict:
        return {
            "calls": self.calls,
            "cache_hits": self.cache_hits,
            "input_tokens": self.input_tokens,
            "output_tokens": self.output_tokens,
            "cost_usd": round(self.cost, 6),
            "seconds": round(self.seconds, 2),
        }


def make_client():
    """The real OpenAI client, or the fake one in DRY_RUN mode."""
    if config.dry_run():
        from briefme.fake import FakeClient

        return FakeClient()
    from openai import OpenAI

    # The SDK already retries 429/5xx/timeouts with exponential backoff; we raise the count
    # and set a timeout so one slow call can't hang a web request forever.
    return OpenAI(max_retries=3, timeout=60)


class LLM:
    def __init__(self, client=None, model: str | None = None, cache=None, meter: Meter | None = None):
        self.client = client if client is not None else make_client()
        self.model = model or config.model_name()
        self.cache = cache
        self.meter = meter or Meter()
        # Summaries don't need "thinking". Reasoning tokens are billed as output, so turn it off.
        # Set BRIEFME_REASONING=low/medium to experiment, or "" to not send the parameter at all.
        self.reasoning = os.getenv("BRIEFME_REASONING", "none")

    def _extra(self) -> dict:
        return {"reasoning": {"effort": self.reasoning}} if self.reasoning and self.model != "fake-model" else {}

    # ---- plain text ----
    def complete(self, instructions: str, input: str, max_output_tokens: int = 800, step: str = "call") -> str:
        key = make_key(kind="text", model=self.model, i=instructions, x=input, m=max_output_tokens)
        if self.cache and (hit := self.cache.get(key)) is not None:
            self.meter.cache_hits += 1
            return hit

        start = time.perf_counter()
        resp = self.client.responses.create(
            model=self.model,
            instructions=instructions,  # the system prompt
            input=input,                # the user message (here: the document)
            max_output_tokens=max_output_tokens,
            **self._extra(),
        )
        self.meter.add(self.model, step, resp.usage, time.perf_counter() - start)
        if self.cache:
            self.cache.set(key, resp.output_text)
        return resp.output_text

    # ---- streaming (Day 2) ----
    def stream(self, instructions: str, input: str, max_output_tokens: int = 800, step: str = "stream") -> Iterator[str]:
        """Yield text pieces as the model writes them. Same tokens, same cost, much better UX."""
        start = time.perf_counter()
        events = self.client.responses.create(
            model=self.model,
            instructions=instructions,
            input=input,
            max_output_tokens=max_output_tokens,
            stream=True,  # server sends Server-Sent Events instead of one JSON body
            **self._extra(),
        )
        for event in events:
            if event.type == "response.output_text.delta":
                yield event.delta  # a few characters of new text
            elif event.type == "response.completed":
                self.meter.add(self.model, step, event.response.usage, time.perf_counter() - start)

    # ---- structured output (Day 2) ----
    def parse(self, instructions: str, input: str, schema: type[T], max_output_tokens: int = 1200, step: str = "parse") -> T:
        """Ask for JSON that matches a Pydantic model, and get back a validated object."""
        key = make_key(kind="parse", schema=schema.__name__, model=self.model, i=instructions, x=input, m=max_output_tokens)
        if self.cache and (hit := self.cache.get(key)) is not None:
            self.meter.cache_hits += 1
            return schema.model_validate_json(hit)

        start = time.perf_counter()
        resp = self.client.responses.parse(
            model=self.model,
            instructions=instructions,
            input=input,
            text_format=schema,  # SDK turns the Pydantic class into a JSON Schema the model must follow
            max_output_tokens=max_output_tokens,
            **self._extra(),
        )
        self.meter.add(self.model, step, resp.usage, time.perf_counter() - start)
        result = resp.output_parsed
        if result is None:  # the model refused, or ran out of output tokens mid-JSON
            raise RuntimeError("Model returned no parsed output (refusal or max_output_tokens too low).")
        if self.cache:
            self.cache.set(key, result.model_dump_json())
        return result
