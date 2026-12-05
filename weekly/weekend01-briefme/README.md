# BriefMe: a weekend summarizer project

Summarize anything from a two-line email to a 300-page report, with a predicted bill, live streaming, a structured brief and an eval suite. Built over one weekend, one concept per step.

![BriefMe architecture](../../docs/assets/diagrams/summarizer-architecture.svg)

| | Lesson page (theory, animations, quiz) | Steps |
| --- | --- | --- |
| **Saturday** | [Day 1](https://priyangavenkateshkumar.github.io/ai-engineer-journey/lessons/weekend-briefme-day1.html) | 1 tokens, context window, cost · 2 prompting · 3 chunking · 4 stuff vs map-reduce vs refine |
| **Sunday** | [Day 2](https://priyangavenkateshkumar.github.io/ai-engineer-journey/lessons/weekend-briefme-day2.html) | 5 structured output · 6 streaming, cache, latency · 7 evaluation · 8 API, UI, Docker, deploy |

Notebook (theory + code, runs in Colab with or without a key): [`notebooks/weekend01/briefme_summarizer.ipynb`](../../notebooks/weekend01/briefme_summarizer.ipynb)

## Setup

```bash
cd weekly/weekend01-briefme
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env          # add OPENAI_API_KEY (never commit .env)
pytest -q                     # 33 tests, offline, free
```

No key? Set `BRIEFME_DRY_RUN=1` (or leave the key empty). A free fake model answers, so every command works.

## Commands

```bash
python -m briefme.cli estimate data/postmortem.txt                 # tokens, strategy, calls, $ (no model call)
python -m briefme.cli summarize data/standup.txt --style executive # tldr | bullets | executive | eli5
python -m briefme.cli summarize data/postmortem.txt --strategy refine --chunk-tokens 800
python -m briefme.cli summarize data/postmortem.txt --stream       # live output + time to first token
python -m briefme.cli summarize data/standup.txt --cache           # run twice: the second is free
python -m briefme.cli compare data/postmortem.txt --chunk-tokens 800   # stuff vs map-reduce vs refine
python -m briefme.cli brief data/standup.txt [--json]              # structured brief (Pydantic)
python -m briefme.cli eval [--judge]                               # golden set + optional LLM judge
uvicorn briefme.api:app --reload                                   # UI at :8000, Swagger at :8000/docs
docker build -t briefme . && docker run --rm -p 8000:8000 -e OPENAI_API_KEY=$OPENAI_API_KEY briefme
```

## Code map

| File | Concept | Day |
| --- | --- | --- |
| `briefme/config.py` | model, prices, cost formula, DRY_RUN switch | 1 |
| `briefme/tokens.py` | local token counting with an offline fallback | 1 |
| `briefme/prompts.py` | the five prompt knobs, grounding, fencing, map/reduce/refine prompts | 1 |
| `briefme/chunking.py` | paragraph → sentence → hard-cut chunking with overlap | 1 |
| `briefme/summarize.py` | stuff, map-reduce (parallel), collapse, refine, auto, streaming, estimate | 1–2 |
| `briefme/llm.py` | one wrapper: cost meter, cache, streaming, structured output, timeouts | 1–2 |
| `briefme/structured.py` | `Brief` Pydantic schema and `responses.parse` | 2 |
| `briefme/cache.py` | SHA-256 keyed memory and disk cache | 2 |
| `briefme/evaluate.py` | compression, coverage, number check, LLM-as-judge, golden-set runner | 2 |
| `briefme/api.py`, `static/index.html` | FastAPI + SSE + a small UI | 2 |
| `briefme/fake.py` | the offline fake client used by DRY_RUN and the tests | both |
| `data/` | synthetic standup, postmortem, prompt-injection sample, `golden.jsonl` | both |

## Cost

Default model `gpt-6-luna` at $0.10 / $0.50 per million input / output tokens (from OpenAI's model page, December 2026; prices change, check [the pricing page](https://developers.openai.com/api/docs/pricing)). All labs together: about **$0.02**.

All data is synthetic. Do not paste confidential documents into a summarizer you haven't secured (see the production lens on Day 2).
