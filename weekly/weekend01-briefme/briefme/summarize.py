"""The three ways to summarize, and an 'auto' picker. The heart of Day 1.

STUFF       whole doc in one call.         Best quality. Only if it fits (and is cheap enough).
MAP-REDUCE  summarize chunks in PARALLEL,  Fast (parallel), scales to any size.
            then summarize the summaries.  Can lose links between distant parts.
REFINE      walk the chunks IN ORDER,      Keeps the story flowing. Slow (sequential),
            updating one running summary.  early details can get squeezed out.

Web-dev bridge: map-reduce ≈ Promise.all() over pages then a reducer;
refine ≈ array.reduce() with an async step, one at a time.
"""

from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, field
from typing import Iterator

from briefme import config, prompts
from briefme.chunking import Chunk, chunk_text
from briefme.llm import LLM
from briefme.tokens import count_tokens


@dataclass
class SummaryResult:
    summary: str
    strategy: str
    n_chunks: int
    partials: list[str] = field(default_factory=list)  # map outputs / refine steps, for debugging
    usage: dict = field(default_factory=dict)


def choose_strategy(n_tokens: int, stuff_limit: int = config.STUFF_LIMIT_TOKENS) -> str:
    return "stuff" if n_tokens <= stuff_limit else "map_reduce"


def stuff(text: str, llm: LLM, system: str) -> str:
    return llm.complete(system, prompts.wrap_document(text), step="stuff")


def map_step(chunks: list[Chunk], llm: LLM, max_workers: int = 4) -> list[str]:
    """Summarize every chunk. Threads let the network waits overlap (like Promise.all)."""

    def one(c: Chunk) -> str:
        return llm.complete(prompts.MAP_INSTRUCTIONS, prompts.map_input(c.text, c.index, len(chunks)),
                            max_output_tokens=400, step=f"map {c.index + 1}")

    with ThreadPoolExecutor(max_workers=max_workers) as pool:
        return list(pool.map(one, chunks))  # pool.map keeps the original order


def collapse(partials: list[str], llm: LLM, budget: int) -> list[str]:
    """If the partial summaries together are still too big for one call, merge them in groups first."""
    while count_tokens("\n\n".join(partials)) > budget and len(partials) > 1:
        groups, group = [], []
        for p in partials:
            if group and count_tokens("\n\n".join(group + [p])) > budget:
                groups.append(group)
                group = []
            group.append(p)
        groups.append(group)
        if len(groups) == len(partials):  # each group is a single partial: merging can't shrink it further
            break
        partials = [llm.complete(prompts.MAP_INSTRUCTIONS, prompts.reduce_input(g), max_output_tokens=500, step="collapse")
                    for g in groups]
    return partials


def map_reduce(chunks: list[Chunk], llm: LLM, system: str, budget: int) -> tuple[str, list[str]]:
    partials = map_step(chunks, llm)
    merged = collapse(partials, llm, budget)
    return llm.complete(system, prompts.reduce_input(merged), step="reduce"), partials


def refine(chunks: list[Chunk], llm: LLM, system: str) -> tuple[str, list[str]]:
    steps = [llm.complete(system, prompts.wrap_document(chunks[0].text), step="refine 1")]
    for c in chunks[1:]:
        steps.append(llm.complete(system, prompts.refine_input(steps[-1], c.text, c.index, len(chunks)),
                                  step=f"refine {c.index + 1}"))
    return steps[-1], steps


def summarize(
    text: str,
    llm: LLM | None = None,
    strategy: str = "auto",
    style: str = "bullets",
    audience: str = "a busy professional",
    chunk_tokens: int = config.DEFAULT_CHUNK_TOKENS,
    overlap_tokens: int = config.DEFAULT_OVERLAP_TOKENS,
) -> SummaryResult:
    if not text.strip():
        raise ValueError("Nothing to summarize: the text is empty.")
    llm = llm or LLM()
    system = prompts.system_prompt(style, audience)
    n_tokens = count_tokens(text)
    if strategy == "auto":
        strategy = choose_strategy(n_tokens)

    if strategy == "stuff":
        summary, partials, n = stuff(text, llm, system), [], 1
    else:
        chunks = chunk_text(text, chunk_tokens, overlap_tokens)
        n = len(chunks)
        if strategy == "map_reduce":
            summary, partials = map_reduce(chunks, llm, system, budget=chunk_tokens)
        elif strategy == "refine":
            summary, partials = refine(chunks, llm, system)
        else:
            raise ValueError(f"Unknown strategy {strategy!r}: use auto, stuff, map_reduce or refine")
    return SummaryResult(summary, strategy, n, partials, llm.meter.summary())


def summarize_stream(
    text: str,
    llm: LLM | None = None,
    style: str = "bullets",
    audience: str = "a busy professional",
    chunk_tokens: int = config.DEFAULT_CHUNK_TOKENS,
) -> Iterator[dict]:
    """Like summarize(), but yields events for a live UI.

    {"type": "progress", "message": ...}  while long docs are being mapped
    {"type": "delta", "text": ...}        pieces of the final summary
    {"type": "done", "usage": {...}}      at the end
    """
    if not text.strip():
        raise ValueError("Nothing to summarize: the text is empty.")
    llm = llm or LLM()
    system = prompts.system_prompt(style, audience)
    n_tokens = count_tokens(text)
    strategy = choose_strategy(n_tokens)
    yield {"type": "progress", "message": f"{n_tokens:,} tokens -> strategy: {strategy}"}

    if strategy == "stuff":
        final_input = prompts.wrap_document(text)
    else:
        chunks = chunk_text(text, chunk_tokens)
        yield {"type": "progress", "message": f"Split into {len(chunks)} chunks; summarizing them in parallel..."}
        partials = collapse(map_step(chunks, llm), llm, budget=chunk_tokens)
        yield {"type": "progress", "message": "Merging the partial summaries..."}
        final_input = prompts.reduce_input(partials)

    for piece in llm.stream(system, final_input, step="final"):
        yield {"type": "delta", "text": piece}
    yield {"type": "done", "strategy": strategy, "usage": llm.meter.summary()}


def estimate(text: str, model: str | None = None, chunk_tokens: int = config.DEFAULT_CHUNK_TOKENS) -> dict:
    """Predict calls, tokens and dollars BEFORE spending anything (a dry 'EXPLAIN' for LLM jobs)."""
    model = model or config.model_name()
    n = count_tokens(text)
    strategy = choose_strategy(n)
    system_overhead = 120  # tokens of instructions per call, roughly
    if strategy == "stuff":
        calls, tin, tout = 1, n + system_overhead, 400
    else:
        k = max(1, -(-n // chunk_tokens))  # ceil division
        calls = k + 1
        tin = n + k * system_overhead + k * 300 + system_overhead  # map inputs + reduce input
        tout = k * 300 + 400
    return {"tokens": n, "strategy": strategy, "calls": calls, "est_input_tokens": tin,
            "est_output_tokens": tout, "est_cost_usd": round(config.cost_usd(model, tin, tout), 6)}
