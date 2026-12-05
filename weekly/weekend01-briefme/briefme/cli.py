"""Command line for BriefMe.

  python -m briefme.cli estimate data/postmortem.txt
  python -m briefme.cli summarize data/standup.txt --style executive
  python -m briefme.cli summarize data/postmortem.txt --strategy refine --chunk-tokens 800
  python -m briefme.cli summarize data/standup.txt --stream
  python -m briefme.cli brief data/standup.txt            # structured JSON brief
  python -m briefme.cli compare data/postmortem.txt --chunk-tokens 800
  python -m briefme.cli eval --judge

No OPENAI_API_KEY (or BRIEFME_DRY_RUN=1)? Everything runs on the free fake model.
"""

import argparse
import json
import sys
import time
from pathlib import Path

from dotenv import load_dotenv

from briefme import config
from briefme.cache import DiskCache
from briefme.evaluate import compression_ratio, run_golden_set, unsupported_numbers
from briefme.llm import LLM
from briefme.prompts import STYLES
from briefme.structured import brief_to_markdown, structured_brief
from briefme.summarize import estimate, summarize, summarize_stream

ROOT = Path(__file__).resolve().parent.parent


def _read(path: str) -> str:
    return Path(path).read_text(encoding="utf-8")


def _usage_line(u: dict) -> str:
    return (f"calls={u['calls']} cache_hits={u['cache_hits']} in={u['input_tokens']:,} "
            f"out={u['output_tokens']:,} cost=${u['cost_usd']:.6f} model_time={u['seconds']}s")


def main(argv: list[str] | None = None) -> int:
    load_dotenv()
    p = argparse.ArgumentParser(prog="briefme", description="Summarize documents of any length.")
    sub = p.add_subparsers(dest="cmd", required=True)

    e = sub.add_parser("estimate", help="predict tokens, calls and cost without calling the model")
    e.add_argument("file")

    s = sub.add_parser("summarize", help="summarize a text file")
    s.add_argument("file")
    s.add_argument("--strategy", default="auto", choices=["auto", "stuff", "map_reduce", "refine"])
    s.add_argument("--style", default="bullets", choices=sorted(STYLES))
    s.add_argument("--audience", default="a busy professional")
    s.add_argument("--chunk-tokens", type=int, default=config.DEFAULT_CHUNK_TOKENS)
    s.add_argument("--stream", action="store_true", help="print the summary as it is written")
    s.add_argument("--cache", action="store_true", help="reuse answers for identical requests")

    b = sub.add_parser("brief", help="structured brief (title, TL;DR, decisions, action items)")
    b.add_argument("file")
    b.add_argument("--json", action="store_true", help="print raw JSON instead of markdown")

    c = sub.add_parser("compare", help="run stuff, map_reduce and refine side by side")
    c.add_argument("file")
    c.add_argument("--chunk-tokens", type=int, default=800)

    ev = sub.add_parser("eval", help="run the golden set in data/golden.jsonl")
    ev.add_argument("--judge", action="store_true", help="also grade with LLM-as-judge (costs a call per case)")

    a = p.parse_args(argv)
    if config.dry_run():
        print("[DRY_RUN] using the fake model: free, offline, extractive.\n", file=sys.stderr)

    if a.cmd == "estimate":
        print(json.dumps(estimate(_read(a.file)), indent=2))

    elif a.cmd == "summarize":
        text = _read(a.file)
        llm = LLM(cache=DiskCache() if a.cache else None)
        if a.stream:
            t0 = time.perf_counter()
            first = None
            for ev_ in summarize_stream(text, llm, a.style, a.audience, a.chunk_tokens):
                if ev_["type"] == "progress":
                    print(f"… {ev_['message']}", file=sys.stderr)
                elif ev_["type"] == "delta":
                    first = first or time.perf_counter() - t0  # time to first token (TTFT)
                    print(ev_["text"], end="", flush=True)
                else:
                    print(f"\n\n{_usage_line(ev_['usage'])}  ttft={first or 0:.2f}s", file=sys.stderr)
        else:
            r = summarize(text, llm, a.strategy, a.style, a.audience, a.chunk_tokens)
            print(r.summary)
            print(f"\nstrategy={r.strategy} chunks={r.n_chunks} {_usage_line(r.usage)}", file=sys.stderr)

    elif a.cmd == "brief":
        brief = structured_brief(_read(a.file))
        print(brief.model_dump_json(indent=2) if a.json else brief_to_markdown(brief))

    elif a.cmd == "compare":
        text = _read(a.file)
        print(f"{'strategy':<11} {'calls':>5} {'in tok':>8} {'out tok':>8} {'cost $':>10} {'secs':>6} "
              f"{'compress':>8} {'bad nums':>8}")
        for strat in ["stuff", "map_reduce", "refine"]:
            t0 = time.perf_counter()
            r = summarize(text, LLM(), strat, chunk_tokens=a.chunk_tokens)
            u = r.usage
            print(f"{strat:<11} {u['calls']:>5} {u['input_tokens']:>8,} {u['output_tokens']:>8,} "
                  f"{u['cost_usd']:>10.6f} {time.perf_counter() - t0:>6.2f} "
                  f"{compression_ratio(text, r.summary):>8.2f} {len(unsupported_numbers(text, r.summary)):>8}")

    elif a.cmd == "eval":
        llm = LLM()
        rows = run_golden_set(ROOT / "data" / "golden.jsonl",
                              lambda src: summarize(src, llm, chunk_tokens=800).summary,
                              llm_judge=llm if a.judge else None)
        for r in rows:
            print(json.dumps(r))
        passed = sum(r["passed"] for r in rows)
        print(f"\n{passed}/{len(rows)} passed  |  {_usage_line(llm.meter.summary())}")
        return 0 if passed == len(rows) else 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
