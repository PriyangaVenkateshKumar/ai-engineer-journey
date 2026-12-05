# AI Engineer Journey

**26 weeks, 2 hours a day, from full-stack engineer to production-ready AI engineer.** Python, OpenAI and Azure. Hands-on from day one: every lesson builds a piece of a real project.

![The journey of one LLM request](docs/assets/diagrams/llm-request-journey.svg)

## Start here

| I want to… | Go to |
| --- | --- |
| Read today's lesson (interactive, with animations and a quiz) | [Lesson site](https://priyangavenkateshkumar.github.io/ai-engineer-journey/) · source in [`docs/lessons/`](docs/lessons/) |
| Run the theory and code together, in Colab | [`notebooks/`](notebooks/) |
| Build the weekly project | [`weekly/`](weekly/) |
| See the whole syllabus, week by week | [`CURRICULUM.md`](CURRICULUM.md) |
| See how every lesson is structured | [`templates/LESSON_TEMPLATE.md`](templates/LESSON_TEMPLATE.md) |

## How a day works

```mermaid
flowchart LR
    A[Recall warm-up<br/>2 questions] --> B[Theory · 60 min<br/>lesson page + diagrams]
    B --> C[Notebook<br/>theory + runnable code]
    C --> D[Lab · 60 min<br/>one piece of the weekly project]
    D --> E[pytest + commit]
    E --> F[Quiz, assignment, post-read]
```

Each lesson has three parts:

1. **Theory:** why it matters, intuition with diagrams, how it works with worked examples, a comparison table, a case study with real numbers, and curated videos.
2. **Hands-on:** a Colab notebook that interleaves explanation and code (runs with no API key in DRY_RUN mode), then the tested lab code in `weekly/`.
3. **Wrap-up:** production lens (cost, latency, security, PII), quiz with explained answers, an assignment with acceptance criteria, a post-read and a commit message.

## The roadmap

| Phase | Weeks | Topics | Weekly projects |
| --- | --- | --- | --- |
| 0 · Python for AI | 1 | typing, Pydantic, async, FastAPI, pandas, first API call, tokens, cost | AskCLI |
| 1 · LLM foundations | 2–3 | tokenizers, embeddings, attention from scratch, decoding strategies, base vs chat vs reasoning models, prompting, structured output | Token Lab, ResumeParser |
| 2 · Summariser | 4 | chunking, map-reduce, refine, long context, streaming to React | PodBrief |
| 3 · Chatbot | 5–6 | memory, sessions, moderation, PII masking, prompt injection, embeddings deep dive | ChefBot, TripMate |
| 4 · RAG | 7–8 | chunking strategies, vector DBs, hybrid search, reranking, HyDE, GraphRAG, multimodal RAG, LlamaIndex | RepoChat, ContractQA |
| 5 · Tool calling | 9 | tool schemas, validation, auth on tools, MCP servers | DayPilot |
| 6 · Agents | 10–12 | agent loop from scratch, ReAct, reflection, memory, LangGraph, human-in-the-loop, CrewAI, AutoGen, web agents | ResearchAgent, ReturnsAgent, CodeCrew |
| 7 · Evaluation | 13 | golden sets, LLM-as-judge, RAG and agent evals, tracing, CI gates, DSPy | EvalBench |
| 8 · Training | 14–17 | classic ML, metrics, PyTorch, CNNs, fine-tuning, LoRA, QLoRA, DPO | HomeValue, FraudSpotter, LeafDoctor, TicketSense |
| 9 · Inference | 18–19 | prefill/decode, KV cache, vLLM, quantisation, speculative decoding, caching, routing | LocalLLM Bench, SmartRouter |
| 10 · Production | 20–23 | Docker, AKS, Helm, ArgoCD, autoscaling, LLMOps, security, red teaming | Deploy, Scale, DriftWatch, RedTeam Arena |
| 11 · Capstone | 24–26 | vision, voice, diffusion, system design, portfolio | SnapReceipt, design doc, portfolio |

Plus a **production-grade project every 2 weeks** (NoteGenie, DocuBank, ChatDock, CareGuide, BankAssist, ShopPilot, EduTutor, RiskPilot, HelpDesk AI, LLM Gateway, ClaimSnap, OpsCopilot, capstone), built in extra time against a 10-item production checklist. Full details in [`CURRICULUM.md`](CURRICULUM.md).

## Lessons

| Day | Lesson | Notebook | Lab |
| --- | --- | --- | --- |
| 1 | [Your first LLM call, and what it costs](https://priyangavenkateshkumar.github.io/ai-engineer-journey/lessons/day01.html) | [Colab](https://colab.research.google.com/github/PriyangaVenkateshKumar/ai-engineer-journey/blob/main/notebooks/week01/day01_first_llm_call.ipynb) · [GitHub](notebooks/week01/day01_first_llm_call.ipynb) | [AskCLI piece 1](weekly/week01-askcli) |

### Weekend projects

| Weekend | Lessons | Notebook | Code |
| --- | --- | --- | --- |
| BriefMe summarizer | [Day 1: tokens, prompts, chunking, map-reduce](https://priyangavenkateshkumar.github.io/ai-engineer-journey/lessons/weekend-briefme-day1.html) · [Day 2: structured output, streaming, evals, deploy](https://priyangavenkateshkumar.github.io/ai-engineer-journey/lessons/weekend-briefme-day2.html) | [Colab](https://colab.research.google.com/github/PriyangaVenkateshKumar/ai-engineer-journey/blob/main/notebooks/weekend01/briefme_summarizer.ipynb) | [weekend01-briefme](weekly/weekend01-briefme) |

## Repository layout

```
docs/                 GitHub Pages site
  index.html          roadmap + list of lessons
  lessons/dayNN.html  interactive lesson pages
  assets/diagrams/    SVG diagrams shared by pages and notebooks
notebooks/weekWW/     Colab-ready notebooks, one per day
weekly/weekWW-name/   weekly project code + pytest tests
production/           production-grade projects (from the first 2-week block)
templates/            lesson page and notebook templates
CURRICULUM.md         the full 26-week syllabus
```

## Setup (once)

```bash
python3 -m venv .venv && source .venv/bin/activate   # a private node_modules for Python
pip install -r weekly/week01-askcli/requirements.txt
cp weekly/week01-askcli/.env.example weekly/week01-askcli/.env   # add OPENAI_API_KEY, never commit it
```

For Colab, add `OPENAI_API_KEY` under the 🔑 Secrets panel instead.

Progress is tracked in Notion (Daily Log + Project Tracker). Data in this repo is synthetic or public only.
