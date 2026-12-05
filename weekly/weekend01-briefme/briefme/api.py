"""The web API. Day 2: wrap the summarizer in FastAPI, stream with Server-Sent Events.

Run:   uvicorn briefme.api:app --reload      then open http://localhost:8000
Docs:  http://localhost:8000/docs            (Swagger UI, generated from the types below)

Bridge: FastAPI ≈ Express + zod + Swagger generated for free. Endpoints are plain `def`
(not async) because the OpenAI calls block; FastAPI runs them in a thread pool for us.
"""

import json
from pathlib import Path
from typing import Literal

from dotenv import load_dotenv
from fastapi import Depends, FastAPI, HTTPException
from fastapi.responses import FileResponse, StreamingResponse
from pydantic import BaseModel, Field

from briefme import config
from briefme.cache import MemoryCache
from briefme.llm import LLM
from briefme.structured import Brief, structured_brief
from briefme.summarize import estimate, summarize, summarize_stream

load_dotenv()
STATIC = Path(__file__).parent / "static"
MAX_CHARS = 400_000  # ≈100k tokens. A guardrail against a $$$ upload (and a cheap DoS).

app = FastAPI(title="BriefMe", version="1.0", description="Summarize documents of any length.")
_cache = MemoryCache()  # shared across requests; use Redis when you run more than one replica


def get_llm() -> LLM:
    """A fresh LLM per request (so each request has its own cost meter), sharing one cache.
    Tests replace this with a fake via app.dependency_overrides (like DI in NestJS)."""
    return LLM(cache=_cache)


class SummarizeIn(BaseModel):
    text: str = Field(min_length=1, max_length=MAX_CHARS)
    style: Literal["tldr", "bullets", "executive", "eli5"] = "bullets"
    strategy: Literal["auto", "stuff", "map_reduce", "refine"] = "auto"
    audience: str = Field(default="a busy professional", max_length=100)


class SummarizeOut(BaseModel):
    summary: str
    strategy: str
    n_chunks: int
    usage: dict


class TextIn(BaseModel):
    text: str = Field(min_length=1, max_length=MAX_CHARS)


@app.get("/", include_in_schema=False)
def home():
    return FileResponse(STATIC / "index.html")


@app.get("/healthz")
def healthz():
    """Liveness probe for Docker/Kubernetes."""
    return {"ok": True, "model": config.model_name(), "dry_run": config.dry_run()}


@app.post("/api/estimate")
def api_estimate(body: TextIn):
    return estimate(body.text)


@app.post("/api/summarize", response_model=SummarizeOut)
def api_summarize(body: SummarizeIn, llm: LLM = Depends(get_llm)):
    try:
        r = summarize(body.text, llm, body.strategy, body.style, body.audience)
    except ValueError as err:
        raise HTTPException(status_code=422, detail=str(err))
    return SummarizeOut(summary=r.summary, strategy=r.strategy, n_chunks=r.n_chunks, usage=r.usage)


@app.post("/api/brief", response_model=Brief)
def api_brief(body: TextIn, llm: LLM = Depends(get_llm)):
    return structured_brief(body.text, llm)


@app.post("/api/summarize/stream")
def api_stream(body: SummarizeIn, llm: LLM = Depends(get_llm)):
    """Server-Sent Events: the response stays open and we write `data: {...}\\n\\n` per event.
    The browser reads it with fetch() + a stream reader (see static/index.html)."""

    def events():
        try:
            for ev in summarize_stream(body.text, llm, body.style, body.audience):
                yield f"data: {json.dumps(ev)}\n\n"
        except Exception as err:  # once streaming has started we can't change the status code
            yield f"data: {json.dumps({'type': 'error', 'message': str(err)})}\n\n"

    return StreamingResponse(events(), media_type="text/event-stream",
                             headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"})
