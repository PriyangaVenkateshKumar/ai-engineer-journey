"""Build GenAI Foundations chapters.
python3 build.py            -> dist/site/genai/chNN/index.html and dist/artifact/chNN.html
python3 build.py check [chNN ...]  -> run exercise solutions/starters
"""
import html, json, re, sys, pathlib
ROOT = pathlib.Path(__file__).parent
sys.path.insert(0, str(ROOT / "common"))
from build_check import parse, run

CH = json.loads((ROOT / "chapters.json").read_text())
SITE = "https://my-useful-gadget.web.app"
LEVEL = {"core": "CORE", "stretch": "STRETCH", "boss": "BOSS"}
SEP = "\n# ---------- tests: leave these below, press Run ----------\n"
CSS = (ROOT / "common/base.css").read_text() + (ROOT / "common/extra.css").read_text()
RUNNER = (ROOT / "common/runner.js").read_text()
ART = json.loads((ROOT / "artifact_urls.json").read_text()) if (ROOT / "artifact_urls.json").exists() else {}

def render(e):
    editor = e["starter"].rstrip() + "\n" + SEP + e["tests"].rstrip() + "\n"
    return f'''
<div class="lab" data-id="{e["id"]}">
 <h4>Exercise {e["id"]} · {html.escape(e["title"])} <span class="tag {e["level"]}">{LEVEL[e["level"]]}</span> <span class="mins">about {e["mins"]} min</span></h4>
 {e["prompt"].strip()}
 <textarea class="ed" spellcheck="false" autocapitalize="off" autocomplete="off" aria-label="Code editor for exercise {e["id"]}">{html.escape(editor)}</textarea>
 <div class="btns"><button class="btn pri run">Run tests</button><button class="btn reset">Reset</button><button class="btn copy" data-l="Copy code">Copy code</button><span class="status" aria-live="polite"></span></div>
 <pre class="out" aria-live="polite"></pre>
 <details><summary>Show solution (try for 20 minutes first)</summary>
  <div class="btns"><button class="btn copysol" data-l="Copy solution">Copy solution</button></div>
  <pre class="sol"><code>{html.escape(e["solution"].rstrip())}</code></pre>
 </details>
</div>'''

def link(slug, mode):
    if slug == "home":
        return "/genai/" if mode == "site" else (ART.get("home") or SITE + "/genai/")
    return f"/genai/{slug}/" if mode == "site" else (ART.get(slug) or f"{SITE}/genai/{slug}/")

def build(i, c, mode):
    d = ROOT / c["slug"]
    body = (d / "body.html").read_text()
    exs = {}
    if (d / "ex.txt").exists():
        for e in parse(d / "ex.txt"):
            exs[e["id"]] = e
    used = set()
    def sub(m):
        used.add(m.group(1)); return render(exs[m.group(1)])
    body = re.sub(r"\{\{EX:(\w+)\}\}", sub, body)
    assert set(exs) == used, (c["slug"], set(exs) ^ used)
    body = re.sub(r"\{\{LINK:(\w+)\}\}", lambda m: link(m.group(1), mode), body)
    prev = CH[i - 1] if i > 0 else None
    nxt = CH[i + 1] if i + 1 < len(CH) else None
    nav = f'<a href="{link("home", mode)}">GenAI Foundations · all chapters</a><span>'
    if prev: nav += f'<a href="{link(prev["slug"], mode)}">← Ch {i}</a> · '
    nav += f'Chapter {i+1} of {len(CH)}'
    if nxt: nav += f' · <a href="{link(nxt["slug"], mode)}">Ch {i+2} →</a>'
    nav += '</span>'
    foot = '<div class="chnav">' + (f'<a class="btn" href="{link(prev["slug"], mode)}">← {html.escape(prev["short"])}</a>' if prev else '<span></span>') + \
           (f'<a class="btn pri" href="{link(nxt["slug"], mode)}">Next: {html.escape(nxt["short"])} →</a>' if nxt else f'<a class="btn pri" href="{link("home", mode)}">Back to all chapters</a>') + '</div>'
    body = body.replace("{{FOOTNAV}}", foot)
    viz = (d / "viz.js").read_text() if (d / "viz.js").exists() else ""
    out = f'''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(c["title"])}</title>
<meta name="claude:search" content="{html.escape(c["search"])}">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Hanken+Grotesk:wght@400;500;700&family=JetBrains+Mono:wght@400;500&display=swap" rel="stylesheet">
<style>
/* VOICE patient teacher, workbook density; simple words, deep content
   IDEA a lab notebook: every idea is a drawing you can poke, then code you can run
   PICTURE one live mechanism per chapter (sampler, attention grid, chunker, judge)
   COLOUR white ground, black ink, safety-yellow "you are here" accents, same as Python for AI
   TYPE Hanken Grotesk + JetBrains Mono
   LAYOUT nav strip, hero with the live picture, sticky section links, alternating bands */
{CSS}
</style>
</head>
<body>
<nav class="topnav">{nav}</nav>
{body}
<script>
{{
const $ = id => document.getElementById(id);
const esc = s => String(s).replace(/[&<>"']/g, c => ({{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}}[c]));
const reduceMotion = matchMedia("(prefers-reduced-motion: reduce)").matches;
const KEYPREFIX = "genai-{c["slug"]}-";
{viz}
{RUNNER}
}}
</script>
</body></html>
'''
    return out

SUMMARY = {
 "ch01": "What an AI engineer does, the five layers of tools, one API call explained, token cost maths, a first look at RAG, agents and vLLM.",
 "ch02": "Tokens and BPE, embeddings, RoPE, self-attention with every number, causal masks, KV cache memory, counting 124M parameters, pretraining to RLHF.",
 "ch03": "Generation vs reasoning models, base vs chat, chat templates, temperature, greedy, beam, top-k, top-p, streaming, structured output, function calling.",
 "ch04": "Prompt anatomy, few-shot, chain of thought, self-consistency, ReAct agents, grounded RAG prompts, Jinja templates, prompt regression gates.",
 "ch05": "Cosine, dot, L2, L1, normalisation, bi- vs cross-encoders, how SBERT is trained, retrieval metrics, fine-tuning with hard negatives.",
 "ch06": "Six chunking strategies, vector databases, HNSW, HyDE, reranking, BM25 hybrid search with RRF, RAG in production.",
 "ch07": "CNNs, Vision Transformers, YOLO, IoU and NMS, focal loss, CLIP, multimodal RAG with ColPali and vision-language models.",
 "ch08": "Why evals are hard, classification metrics, BLEU, ROUGE, BERTScore, LLM-as-a-judge and its biases, kappa, tracing with Opik.",
 "ch09": "OWASP Top 10 for LLMs, direct and indirect prompt injection, PII redaction, Llama Guard gates, safe tools and output, red teaming.",
}

def build_home(mode):
    body = (ROOT / "home_body.html").read_text()
    cards = "".join(
        f'<div><h5><a href="{link(c["slug"], mode)}">{i+1} · {html.escape(c["short"])}</a></h5><p>{html.escape(SUMMARY[c["slug"]])}</p><p class="mut" style="font-size:14px">From notebook {html.escape(c["src"])}</p></div>'
        for i, c in enumerate(CH))
    body = body.replace("{{CARDS}}", cards)
    return f'''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>GenAI Foundations · all chapters</title>
<meta name="claude:search" content="Home page of GenAI Foundations, a nine-chapter beginner-friendly course on building AI apps: LLM basics, transformers, APIs and decoding, prompt engineering, embeddings, RAG, vision and multimodal, evals and LLM security. Lists every chapter with a summary and maps each source notebook to its chapter.">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Hanken+Grotesk:wght@400;500;700&family=JetBrains+Mono:wght@400;500&display=swap" rel="stylesheet">
<style>
/* VOICE patient teacher; IDEA a course syllabus; PICTURE chapter cards; COLOUR white, black, safety yellow; TYPE Hanken Grotesk; LAYOUT title, cards, table */
{CSS}
.cards h5 a{{text-decoration:none}}.cards h5 a:hover{{text-decoration:underline}}
</style>
</head>
<body>
<nav class="topnav"><a href="{"/" if mode == "site" else SITE + "/"}">All courses</a><span>GenAI Foundations</span></nav>
{body}
</body></html>
'''

def main():
    if len(sys.argv) > 1 and sys.argv[1] == "check":
        want = set(sys.argv[2:])
        bad = 0
        for c in CH:
            if want and c["slug"] not in want: continue
            p = ROOT / c["slug"] / "ex.txt"
            if not p.exists(): continue
            for e in parse(p):
                rc, out = run(e["solution"] + "\n" + e["tests"])
                rc2, _ = run(e["starter"] + "\n" + e["tests"])
                ok = rc == 0 and rc2 != 0
                bad += not ok
                print(("OK  " if ok else "FAIL"), c["slug"], e["id"], "" if rc == 0 else out[-900:], "" if rc2 != 0 else "(starter passes!)")
        print("failures:", bad); return
    only = set(sys.argv[1:])
    if not only or "home" in only:
        for mode in ("site", "artifact"):
            p = ROOT / "dist" / ("site/genai/index.html" if mode == "site" else "artifact/home.html")
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(build_home(mode))
        print("home built")
    for i, c in enumerate(CH):
        if only and c["slug"] not in only: continue
        if not (ROOT / c["slug"] / "body.html").exists(): continue
        for mode in ("site", "artifact"):
            out = build(i, c, mode)
            p = ROOT / "dist" / ("site/genai/" + c["slug"] + "/index.html" if mode == "site" else "artifact/" + c["slug"] + ".html")
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(out)
        print(c["slug"], "bytes", len(out))

main()
