"""How good is a summary? Day 2 concept: evals are tests for fuzzy output.

There is no single 'right' summary, so we check properties, from cheap to expensive:

1. Compression     summary is much shorter than the source            free, instant
2. Coverage        must-have facts (from a golden set) are present    free, instant
3. Number check    every number in the summary appears in the source  free, catches a classic hallucination
4. LLM-as-judge    a model grades faithfulness/coverage/clarity 1-5   costs a call, catches subtle errors

Web-dev bridge: 1-3 are unit tests; 4 is like a visual-regression or human QA step, automated.
"""

import json
import re
from pathlib import Path

from pydantic import BaseModel, Field

from briefme import prompts
from briefme.llm import LLM
from briefme.tokens import count_tokens

NUMBER = re.compile(r"\d[\d,]*(?:\.\d+)?%?")


def compression_ratio(source: str, summary: str) -> float:
    """summary tokens / source tokens. 0.05-0.2 is typical for a good summary."""
    return count_tokens(summary) / max(1, count_tokens(source))


def _norm_num(s: str) -> str:
    return s.replace(",", "").rstrip("%")


def unsupported_numbers(source: str, summary: str) -> list[str]:
    """Numbers in the summary that never appear in the source: likely made up (or miscalculated)."""
    src = {_norm_num(n) for n in NUMBER.findall(source)}
    return sorted({n for n in NUMBER.findall(summary) if _norm_num(n) not in src})


def coverage(summary: str, must_include: list[str]) -> float:
    """Share of must-have facts present. Each fact may list synonyms with '|': 'Q3|third quarter'."""
    if not must_include:
        return 1.0
    low = summary.lower()
    hits = sum(any(alt.strip().lower() in low for alt in fact.split("|")) for fact in must_include)
    return hits / len(must_include)


class JudgeVerdict(BaseModel):
    faithfulness: int = Field(ge=1, le=5, description="5 = every claim is supported by the source")
    coverage: int = Field(ge=1, le=5, description="5 = all the important points are included")
    clarity: int = Field(ge=1, le=5, description="5 = easy to read, no repetition")
    unsupported_claims: list[str] = Field(description="Claims in the summary that the source does not support")
    reasoning: str = Field(description="One or two sentences explaining the scores")


JUDGE_INSTRUCTIONS = (
    "You are a strict grader of summaries. Compare the SUMMARY to the SOURCE. "
    "List any claim in the summary that the source does not support. Then score 1-5. "
    "Be harsh: a single invented fact means faithfulness of at most 2."
)


def judge(source: str, summary: str, llm: LLM | None = None) -> JudgeVerdict:
    llm = llm or LLM()
    payload = prompts.wrap_document(source, "source") + "\n\n" + prompts.wrap_document(summary, "summary")
    return llm.parse(JUDGE_INSTRUCTIONS, payload, JudgeVerdict, step="judge")


def run_golden_set(golden_path: str | Path, summarize_fn, llm_judge: LLM | None = None) -> list[dict]:
    """Run every case in a JSONL golden set and return one score row per case.

    Each line: {"id": "...", "file": "data/x.txt", "must_include": ["..."], "min_coverage": 0.8}
    """
    golden_path = Path(golden_path)
    rows = []
    for line in golden_path.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        case = json.loads(line)
        source = (golden_path.parent.parent / case["file"]).read_text(encoding="utf-8")
        summary = summarize_fn(source)
        row = {
            "id": case["id"],
            "compression": round(compression_ratio(source, summary), 3),
            "coverage": round(coverage(summary, case["must_include"]), 2),
            "unsupported_numbers": unsupported_numbers(source, summary),
        }
        row["passed"] = row["coverage"] >= case.get("min_coverage", 0.8) and not row["unsupported_numbers"]
        if llm_judge is not None:
            v = judge(source, summary, llm_judge)
            row.update(faithfulness=v.faithfulness, judge_coverage=v.coverage, clarity=v.clarity)
            row["passed"] = row["passed"] and v.faithfulness >= 4
        rows.append(row)
    return rows
