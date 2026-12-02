# AskCLI — Day 1 lab (Week 1 project, piece 1 of 6)

Today's piece: **the core call + token and cost counter.**

## Setup (5 min)
```bash
python3 -m venv .venv              # like a private node_modules for Python
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt    # like npm install
cp .env.example .env               # then paste your OPENAI_API_KEY into .env
```

## Run
```bash
python -m askcli.ask "Explain Kubernetes to a 5 year old"
python -m askcli.ask "Same question" --model gpt-4.1-nano
pytest -q
```

## Expected output (your text will differ, the shape won't)
```
Kubernetes is like a helpful robot that looks after lots of toy boxes...
------------------------------------------------------------
model=gpt-4o-mini  in=31 tok (local estimate 9)  out=74 tok  cost=$0.000049  latency=1.42s
```
`in` is bigger than the local estimate because the system prompt and message wrapping also count.

```
5 passed, 1 skipped   (or 6 passed when tiktoken can download its vocabulary)
```

## Cost of today's lab
About 30 calls at ~$0.00005 each ≈ **$0.002**. Less than a cent.
