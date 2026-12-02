# Curriculum: full-stack engineer → AI engineer in 26 weeks

> 2 hours a day, 7 days a week: **60 min theory + 60 min hands-on**.
> Every day has an interactive lesson page (`docs/lessons/`), a Colab-ready notebook (`notebooks/`) and one piece of the weekly project (`weekly/`).
> Production-grade projects (`production/`) are built every 2 weeks in extra time and never shorten a lesson.

**How to read this file.** Each week lists its goal, the daily topics, the deep-dive topics the notebooks cover, the visuals to look at, and the "read the source" pick. Topics marked 🔬 are build-from-scratch (no framework). Topics marked 🧩 add the framework version after the scratch version. Topics marked 📈 are optional extensions for fast days.

---

## Map of the whole journey

```mermaid
flowchart LR
    P0[Phase 0<br/>Python for AI<br/>W1] --> P1[Phase 1<br/>LLM foundations<br/>W2-3]
    P1 --> P2[Phase 2<br/>Summariser<br/>W4]
    P2 --> P3[Phase 3<br/>Chatbot<br/>W5-6]
    P3 --> P4[Phase 4<br/>RAG<br/>W6-8]
    P4 --> P5[Phase 5<br/>Tool calling + MCP<br/>W9]
    P5 --> P6[Phase 6<br/>Agents<br/>W10-12]
    P6 --> P7[Phase 7<br/>Evaluation<br/>W13]
    P7 --> P8[Phase 8<br/>Training + fine-tuning<br/>W14-17]
    P8 --> P9[Phase 9<br/>Inference<br/>W18-19]
    P9 --> P10[Phase 10<br/>Deploy, scale, maintain<br/>W20-23]
    P10 --> P11[Phase 11<br/>Multimodal + capstone<br/>W24-26]
```

| Phase | Weeks | You can build after it |
| --- | --- | --- |
| 0 · Python for AI | 1 | A typed, tested Python CLI and API that calls an LLM and reports cost |
| 1 · LLM foundations | 2–3 | Reliable prompts with validated JSON output, chosen with cost and quality in mind |
| 2 · Summariser | 4 | Summaries of documents bigger than the context window |
| 3 · Chatbot | 5–6 | A safe, multi-user chatbot with memory, moderation and PII masking |
| 4 · RAG | 6–8 | Q&A over your own documents, with citations and measured quality |
| 5 · Tool calling + MCP | 9 | Models that call your APIs safely, and an MCP server other apps can use |
| 6 · Agents | 10–12 | Agents with planning, memory, human approval and multiple roles |
| 7 · Evaluation | 13 | An eval harness that blocks quality regressions in CI |
| 8 · Training + fine-tuning | 14–17 | Classic ML models, a small neural net, and a LoRA fine-tune |
| 9 · Inference | 18–19 | Self-hosted open models, benchmarked, quantised, cached and routed |
| 10 · Deploy, scale, maintain | 20–23 | AI services on AKS with autoscaling, LLMOps dashboards and guardrails |
| 11 · Multimodal + capstone | 24–26 | Vision and voice features, a system-design story, and a portfolio |

---

## Topic coverage map

Every topic an AI engineer is asked about in interviews and design reviews, and the week it is taught.

| Area | Topics | Week |
| --- | --- | --- |
| Python for AI | venv/uv, typing, dataclasses, Pydantic, async/await and concurrency, FastAPI, Jupyter/Colab, NumPy, pandas | 1 |
| How LLMs work | next-token prediction, tokenizers (BPE), embeddings, self-attention, causal masking, multi-head attention, positional encoding and RoPE, decoder block 🔬 | 2 |
| Model types | base vs instruct vs chat, chat templates, pretraining → SFT → RLHF/DPO, generation vs reasoning models | 2 |
| Decoding | greedy, beam search, temperature, top-k, top-p (nucleus), repetition penalties, seeds | 2 |
| Providers | OpenAI, Azure OpenAI, Anthropic, Hugging Face Inference, Ollama (local) | 2–3 |
| Prompting | zero-shot, few-shot, chain-of-thought, self-consistency, role and system prompts, delimiters, prompt templates, prompt versioning | 3 |
| Structured output | JSON mode, JSON schema, Pydantic validation, retries on invalid output | 3 |
| Summarisation | extractive vs abstractive, chunking, map-reduce, refine, long-context trade-offs | 4 |
| Document processing | PDF text and tables, OCR, layout-aware parsing, metadata | 4, 8 |
| Chat | memory (buffer, window, summary), sessions in Redis/Postgres, streaming (SSE) to React | 5 |
| Safety | moderation, PII masking, prompt injection, jailbreaks, OWASP Top 10 for LLMs | 6, 23 |
| Embeddings | similarity metrics (cosine, dot, L2), heatmaps, 2D/3D projections, semantic search 🔬 | 6 |
| RAG | chunking strategies (fixed, overlap, recursive, semantic), vector DBs (Chroma, pgvector, Azure AI Search), citations | 7 |
| Advanced RAG | hybrid search (BM25 + vectors), reciprocal rank fusion, reranking, query rewriting, HyDE, agentic RAG, GraphRAG with Cypher, multimodal RAG with CLIP, LlamaIndex 🧩 | 8 |
| Tool calling | JSON-schema tools, parallel calls, validation, auth on tools, idempotency, MCP servers and clients | 9 |
| Agents | agent loop 🔬, ReAct, planning, reflection, short- and long-term memory, failure modes | 10 |
| Agent frameworks | LangChain, LangGraph (state, reducers, checkpoints, Studio), OpenAI Agents SDK, human-in-the-loop, BDI agents 🧩 | 11 |
| Multi-agent | supervisor, hierarchical, swarm and debate patterns, CrewAI, AutoGen, deep agents with skills, browser and web agents | 12 |
| Evaluation | golden datasets, rubric scoring, LLM-as-judge, RAG metrics (faithfulness, relevance), eval CI gates, tracing, DSPy prompt optimisation | 13 |
| Classic ML | regression, trees, XGBoost, train/val/test, overfitting, SHAP | 14 |
| Metrics | precision, recall, F1, ROC-AUC, PR-AUC, class imbalance | 15 |
| Deep learning | tensors, autograd, a tiny MLP 🔬, CNNs, transfer learning, YOLO-style detection overview | 16 |
| Fine-tuning | SFT, OpenAI fine-tuning, LoRA, QLoRA, LoRA hyper-parameters experiments, DPO, when to fine-tune vs prompt vs RAG | 17 |
| Inference | prefill vs decode, KV cache, batching and continuous batching, PagedAttention, vLLM, Ollama, GPU rentals | 18 |
| Optimisation | quantisation (int8, int4, GPTQ, AWQ, GGUF), FlashAttention, speculative decoding, semantic cache, model routing | 19 |
| Deploy | Docker for AI apps, AKS, Helm, ArgoCD, GPU node pools, secrets | 20 |
| Scale | load testing, queue-based autoscaling, rate limits, retries, fallbacks, cost controls | 21 |
| LLMOps | prompt and model versioning, observability, drift, feedback loops, incident runbooks | 22 |
| Security + responsible AI | red teaming, guardrails, audit logs, data residency, bias and fairness | 23 |
| Multimodal | vision models, speech-to-text, text-to-speech, video understanding, diffusion models and image generation | 24 |
| System design | 10M-user AI system design, capacity and cost estimates, trade-off write-ups | 25 |

---

## Week-by-week plan

Each week: Days 1–6 teach one topic and build one piece of the weekly project. Day 7 assembles, demos, reviews and quizzes. Every lesson opens with 2 recall questions from 1, 3 and 7 days earlier.

### Week 1 · Python for AI + first API call  ·  project **AskCLI** (Dev tools)
**Goal:** a typed, tested CLI and API that asks an LLM a question and reports tokens, cost and latency.

| Day | Theory (60 min) | Hands-on (60 min) |
| --- | --- | --- |
| 1 | What an LLM API is, tokens, pricing, generation vs reasoning models, base vs chat models | Core call + token and cost counter 🔬 |
| 2 | Python typing, dataclasses, Pydantic (type safety for AI output) | Typed config that fails fast on a bad model name |
| 3 | async/await, concurrency vs parallelism, why AI apps are I/O bound | Streaming answers, plus 10 calls in parallel with `asyncio.gather` |
| 4 | Messages, roles, multi-turn state | Chat history saved to a JSON file |
| 5 | FastAPI, request validation, OpenAPI docs | FastAPI endpoint wrapping the CLI |
| 6 | NumPy and pandas for AI engineers | Cost report from `usage.csv` with pandas + a chart |
| 7 | Review + quiz | Assemble, demo, push |

**Notebooks:** `notebooks/week01/day01_first_llm_call.ipynb` (and one per day).
**Visuals:** tokenizer playground (Tiktokenizer), request-journey animation, cost-vs-traffic chart.
**Read the source:** the `usage` object in the OpenAI Python SDK.
**Production project P1 starts:** NoteGenie.

### Week 2 · Tokens, embeddings, attention, sampling  ·  project **Token Lab** (Education)
**Goal:** understand what happens inside the model well enough to explain it on a whiteboard.

| Day | Theory | Hands-on |
| --- | --- | --- |
| 1 | Next-token prediction, how BPE tokenizers are built | Build a tiny BPE tokenizer 🔬 |
| 2 | Embeddings: meaning as coordinates, cosine similarity | Embed 20 sentences, plot a similarity heatmap |
| 3 | Self-attention and causal masking, shown visually | Self-attention in NumPy, 15 lines 🔬 |
| 4 | Multi-head attention, positional encoding, RoPE, the decoder block | Assemble a decoder block and run a forward pass 🔬 |
| 5 | Decoding: greedy, beam, temperature, top-k, top-p | Sampling playground: same prompt, 5 settings |
| 6 | Base vs instruct vs chat, chat templates, pretraining → SFT → RLHF | Token Lab page: tokens, cost and temperature side by side |
| 7 | Review + quiz | Demo Token Lab |

**Visuals:** 3Blue1Brown attention chapter, Jay Alammar's Illustrated Transformer and GPT-2, Transformer Explainer, bbycroft.net/llm.
**Read the source:** Karpathy's `minGPT` attention block.
📈 Run a small open model locally with Ollama and compare its chat template with OpenAI's messages.

### Week 3 · Prompting + structured output  ·  project **ResumeParser** (HR)
**Goal:** prompts that are reliable, testable and return validated data.

| Day | Theory | Hands-on |
| --- | --- | --- |
| 1 | Anatomy of a prompt: task, context, format, examples | Prompt playground with versioned prompt files |
| 2 | Few-shot and how examples steer the model | Few-shot field extractor |
| 3 | Chain-of-thought, self-consistency, when reasoning models replace them | Accuracy test: plain vs CoT vs reasoning model |
| 4 | JSON schema, structured outputs, Pydantic | Resume text → validated `Candidate` model |
| 5 | PDF text extraction, retries on invalid output | PDF → JSON with retry and error report |
| 6 | Prompt security 101: injection through documents | Inject a malicious resume and defend against it |
| 7 | Review + quiz | Demo ResumeParser |

**Visuals:** prompt anatomy diagram, CoT vs direct answer comparison.
**Read the source:** OpenAI Cookbook "Structured Outputs" notebook.
**Production project P2 starts:** DocuBank.

### Week 4 · Summariser  ·  project **PodBrief** (Media)
| Day | Theory | Hands-on |
| --- | --- | --- |
| 1 | Extractive vs abstractive summaries | TextRank-style extractive summary 🔬 |
| 2 | Context windows, chunking by tokens | Chunk a 2-hour transcript |
| 3 | Map-reduce summarisation | Map-reduce chapter summaries |
| 4 | Refine summarisation, long-context models, cost trade-offs | Compare map-reduce, refine, one-shot long context |
| 5 | Structured summaries, key quotes with timestamps | Quote extractor with Pydantic |
| 6 | Streaming to React with Server-Sent Events | Stream summaries into a React page |
| 7 | Review + quiz | Demo PodBrief |

**Visuals:** map-reduce vs refine flow diagrams.
📈 Advanced document processing: tables and scanned pages (OCR).

### Week 5 · Chatbot + memory  ·  project **ChefBot** (Food)
| Day | Theory | Hands-on |
| --- | --- | --- |
| 1 | System prompts and personas | ChefBot persona with tests |
| 2 | Memory types: buffer, window, summary | Window memory with a token budget |
| 3 | Long-term memory: user profile facts | Diet and pantry profile extraction |
| 4 | Sessions: Redis vs Postgres | Session store in Redis |
| 5 | Streaming chat UX, cancellation | React chat with streaming |
| 6 | Cost per conversation, trimming strategies | Cost dashboard per session |
| 7 | Review + quiz | Demo ChefBot |

### Week 6 · Chatbot safety + embeddings deep dive  ·  project **TripMate** (Travel)
| Day | Theory | Hands-on |
| --- | --- | --- |
| 1 | Moderation APIs and policy | Moderation middleware |
| 2 | PII detection and masking | PII masker with reversible tokens |
| 3 | Prompt injection and jailbreaks | Break your own bot, then patch it |
| 4 | Embeddings deep dive: similarity metrics, heatmaps, 2D/3D projections | Visualise 200 travel reviews in 3D |
| 5 | Semantic search 🔬 | Search destinations by meaning |
| 6 | RAG in one picture | TripMate answers from a small destination guide |
| 7 | Review + quiz | Demo TripMate |

**Production project P3 starts:** ChatDock.

### Week 7 · RAG basics  ·  project **RepoChat** (Dev tools)
| Day | Theory | Hands-on |
| --- | --- | --- |
| 1 | Why RAG exists, the full pipeline | RAG in 60 lines, no framework 🔬 |
| 2 | Chunking strategies: fixed, overlap, recursive, semantic | Compare 4 chunkers on the same repo, visualised |
| 3 | Vector databases and indexes (HNSW) | Chroma in Docker, then pgvector |
| 4 | Retrieval quality: top-k, metadata filters | Filter by file type and path |
| 5 | Citations and grounded answers | Answers that link to file and line |
| 6 | Measuring RAG: hit rate, MRR | Small retrieval eval set |
| 7 | Review + quiz | Demo RepoChat |

### Week 8 · Advanced RAG  ·  project **ContractQA** (Legal)
| Day | Theory | Hands-on |
| --- | --- | --- |
| 1 | Hybrid search: BM25 + vectors, reciprocal rank fusion | Hybrid retriever 🔬 |
| 2 | Reranking with cross-encoders | Add a reranker, measure the lift |
| 3 | Query rewriting, multi-query, HyDE | Query rewriter |
| 4 | Agentic RAG and GraphRAG (Cypher basics) | Clause graph in Neo4j, graph + vector answers |
| 5 | Multimodal RAG with CLIP | Search contract scans and diagrams by text |
| 6 | Frameworks: LlamaIndex 🧩 | Rebuild ContractQA in LlamaIndex, compare |
| 7 | Review + quiz | Demo ContractQA |

**Production project P4 starts:** CareGuide.

### Week 9 · Tool calling + MCP  ·  project **DayPilot** (Productivity)
| Day | Theory | Hands-on |
| --- | --- | --- |
| 1 | Tool calling = the model returns an RPC request | One weather tool 🔬 |
| 2 | Tool schemas and validation | Calendar + to-do tools with Pydantic |
| 3 | Parallel tool calls, errors, retries | Parallel calls with timeouts |
| 4 | Auth on tools, idempotency, the model never holds raw power | Scoped tokens per tool |
| 5 | MCP: hosts, clients, servers, transports | Build an MCP server for the to-do list |
| 6 | Using MCP servers from an app | DayPilot talks to its MCP server |
| 7 | Review + quiz | Demo DayPilot |

### Week 10 · Agent loop from scratch  ·  project **ResearchAgent** (Research)
| Day | Theory | Hands-on |
| --- | --- | --- |
| 1 | What an agent is: a while-loop with a model inside | Agent loop in 50 lines 🔬 |
| 2 | ReAct: think, act, observe | ReAct trace viewer |
| 3 | Planning: plan-and-execute | Planner + executor |
| 4 | Reflection and self-critique | Critique-and-revise step |
| 5 | Memory: scratchpad, episodic, semantic | Memory for visited sources |
| 6 | Failure modes: loops, hallucinated tools, cost blow-ups | Step and cost budgets |
| 7 | Review + quiz | Demo ResearchAgent |

**Production project P5 starts:** BankAssist.

### Week 11 · Agent frameworks + human approval  ·  project **ReturnsAgent** (E-commerce)
| Day | Theory | Hands-on |
| --- | --- | --- |
| 1 | LangChain building blocks 🧩 | Port the Week 10 loop to LangChain |
| 2 | LangGraph: state, nodes, edges, reducers | Returns workflow graph |
| 3 | Checkpoints, persistence, LangGraph Studio | Resume a paused run |
| 4 | Human-in-the-loop approvals | Refund needs a human click |
| 5 | BDI agents: beliefs, desires, intentions | Refund policy as BDI rules |
| 6 | OpenAI Agents SDK, comparing frameworks | Same agent, two frameworks |
| 7 | Review + quiz | Demo ReturnsAgent |

### Week 12 · Multi-agent  ·  project **CodeCrew** (Software eng)
| Day | Theory | Hands-on |
| --- | --- | --- |
| 1 | Multi-agent patterns: supervisor, hierarchical, swarm, debate | Patterns on paper, then a supervisor 🔬 |
| 2 | CrewAI 🧩 | Planner, coder and tester crew |
| 3 | AutoGen 🧩 | Same crew in AutoGen |
| 4 | Deep agents with skills and sub-agents | Give CodeCrew a reusable skill |
| 5 | Browser and web agents | Agent that reads docs in a headless browser |
| 6 | Coordination costs and when not to use multi-agent | Cost and success comparison |
| 7 | Review + quiz | Demo CodeCrew |

**Production project P6 starts:** ShopPilot.

### Week 13 · Evaluation  ·  project **EvalBench** (QA / MLOps)
| Day | Theory | Hands-on |
| --- | --- | --- |
| 1 | Why evals are hard: non-determinism, many right answers | Golden dataset for ResumeParser |
| 2 | Rubrics and LLM-as-judge, judge bias | Judge with a rubric, checked against your own labels |
| 3 | RAG evals: faithfulness, answer relevance, context precision | Evaluate RepoChat |
| 4 | Agent evals: trajectories and task success | Evaluate ResearchAgent |
| 5 | Tracing and observability (Langfuse / OpenTelemetry) | Trace every call |
| 6 | Evals in CI, DSPy prompt optimisation | GitHub Action that fails on regression |
| 7 | Review + quiz | Demo EvalBench |

### Week 14 · Classic ML  ·  project **HomeValue** (Real estate)
Linear regression from scratch 🔬, gradient descent (TensorFlow Playground), trees and XGBoost, train/val/test, overfitting, SHAP explanations.
**Production project P7 starts:** EduTutor.

### Week 15 · Classification + metrics  ·  project **FraudSpotter** (Banking)
Logistic regression, confusion matrix, precision/recall/F1, ROC-AUC vs PR-AUC, class imbalance (SMOTE, class weights), threshold tuning for business cost.

### Week 16 · PyTorch, neural nets, CNNs  ·  project **LeafDoctor** (Agriculture)
Tensors and autograd, tiny MLP from scratch 🔬, training loops, CNNs, transfer learning on Colab GPU, overview of single-stage object detection (YOLO family) and ONNX export.
**Production project P8 starts:** RiskPilot.

### Week 17 · Fine-tuning  ·  project **TicketSense** (Customer service)
| Day | Theory | Hands-on |
| --- | --- | --- |
| 1 | Prompt vs RAG vs fine-tune decision tree | Baseline with prompting |
| 2 | SFT and datasets: format, size, quality | Build a clean ticket dataset |
| 3 | OpenAI fine-tuning | Fine-tune and compare |
| 4 | LoRA: low-rank adapters, explained visually | LoRA on a small open model (Colab) |
| 5 | QLoRA, rank and alpha experiments | Sweep rank and learning rate |
| 6 | Preference tuning: RLHF and DPO, overview | Compare tuned models with EvalBench |
| 7 | Review + quiz | Demo TicketSense |

### Week 18 · Inference internals  ·  project **LocalLLM Bench** (AI infra)
Prefill vs decode, KV cache, latency vs throughput, batching and continuous batching, PagedAttention, vLLM vs Ollama, renting a GPU (Azure, RunPod), time-to-first-token and tokens-per-second benchmarks.
**Production project P9 starts:** HelpDesk AI.

### Week 19 · Inference optimisation  ·  project **SmartRouter** (AI infra)
Quantisation (int8, int4, GPTQ, AWQ, GGUF) with quality checks, FlashAttention, speculative decoding, prompt caching, semantic cache, cheap-to-expensive model routing.

### Week 20 · Deploy  ·  project: containerise and deploy an earlier project (Platform)
Docker for AI apps (slim images, model weights, Chroma), AKS, Helm, ArgoCD, GPU node pools, secrets with Key Vault.
**Production project P10 starts:** LLM Gateway.

### Week 21 · Scale  ·  project: load-test and autoscale an LLM service (Platform)
k6/Locust load tests, autoscaling on queue depth and tokens, rate limits, retries with backoff, fallback models, scaling patterns for AI applications.

### Week 22 · Maintain / LLMOps  ·  project **DriftWatch** (MLOps)
Prompt and model versioning, dashboards for quality, cost and latency, drift detection, feedback loops, incident runbooks.
**Production project P11 starts:** ClaimSnap.

### Week 23 · Security + responsible AI  ·  project **RedTeam Arena** (Security)
OWASP Top 10 for LLM apps, direct and indirect prompt injection, data exfiltration through tools, guardrails, red teaming, audit logs, data residency, bias and fairness checks.

### Week 24 · Multimodal  ·  project **SnapReceipt** (Personal finance)
Vision models for documents and photos, speech-to-text and text-to-speech, video understanding basics, diffusion models and image generation (how denoising works, when to use it).
**Production project P12 starts:** OpsCopilot.

### Week 25 · System design  ·  project: design doc for a 10M-user AI system (Interview prep)
Requirements, capacity and cost estimates, architecture, RAG vs fine-tune choices, eval plan, failure modes, mock interviews.

### Week 26 · Portfolio  ·  project: portfolio site with live demos (Career)
Case studies, blog posts, demo videos, final mock interviews.
**Production project P13:** capstone of your choice.

---

## What every lesson includes

See [`templates/LESSON_TEMPLATE.md`](templates/LESSON_TEMPLATE.md). In short: an overview with learning objectives, theory in parts with at least 2 diagrams, worked examples, a real-world case study, a Colab notebook that mixes explanation and runnable code, a 60-minute lab that builds a piece of the weekly project, a quiz with answers, a production lens, an assignment, a post-read and references.
