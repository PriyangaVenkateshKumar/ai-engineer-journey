"""Structured summaries. Day 2 concept: ask for DATA, not prose.

A bullet list is nice for humans. Your app needs fields it can render, store, filter
and test: a title, a TL;DR, action items with owners. Pydantic ≈ a TypeScript
interface + zod validation in one class. The SDK turns it into a JSON Schema and the
model is constrained to produce JSON that matches it.
"""

from typing import Literal

from pydantic import BaseModel, Field

from briefme import prompts
from briefme.llm import LLM


class ActionItem(BaseModel):
    owner: str = Field(description="Person or team responsible, or 'unassigned'")
    task: str
    due: str = Field(description="Due date exactly as written in the text, or 'not stated'")


class Brief(BaseModel):
    title: str = Field(description="A short title for the document, max 10 words")
    tldr: str = Field(description="2-3 sentence summary")
    key_points: list[str] = Field(description="3-7 most important points, most important first")
    decisions: list[str] = Field(description="Decisions that were made. Empty list if none")
    action_items: list[ActionItem] = Field(description="Concrete follow-ups. Empty list if none")
    open_questions: list[str] = Field(description="Unresolved questions or risks. Empty list if none")
    sentiment: Literal["positive", "neutral", "negative", "mixed"]


BRIEF_INSTRUCTIONS = (
    "Turn the document into a structured brief. Fill every field. Use empty lists when a "
    "section has nothing; never invent owners or dates.\n" + prompts.GROUNDING
)


def structured_brief(text: str, llm: LLM | None = None) -> Brief:
    """For long docs, pass in a map-reduce summary instead of the raw text."""
    llm = llm or LLM()
    return llm.parse(BRIEF_INSTRUCTIONS, prompts.wrap_document(text), Brief, step="brief")


def brief_to_markdown(b: Brief) -> str:
    lines = [f"# {b.title}", "", b.tldr, "", "## Key points", *[f"- {p}" for p in b.key_points]]
    if b.decisions:
        lines += ["", "## Decisions", *[f"- {d}" for d in b.decisions]]
    if b.action_items:
        lines += ["", "## Action items", *[f"- [ ] **{a.owner}**: {a.task} (due: {a.due})" for a in b.action_items]]
    if b.open_questions:
        lines += ["", "## Open questions", *[f"- {q}" for q in b.open_questions]]
    lines += ["", f"_Sentiment: {b.sentiment}_"]
    return "\n".join(lines)
