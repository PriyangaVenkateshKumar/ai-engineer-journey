"""Renders the "How everything connects" mind map at the top of the hub page.

The data lives in site.json under "mindmap": a list of topics, each with links to the
chapters, projects and classes (from every course) that teach it. build_site.py calls
render_mindmap(site) and puts the result above the course cards.

To add a new chapter to the map: add a link to the right topic in site.json, then run
build_site.py. To add a new course, also add it to COURSES below (name and colour).
"""
from __future__ import annotations

import html
import json
import math

# Course order = learning order. Colours work on light and dark backgrounds.
COURSES = {
    "python-ai": ("Python for AI", "#2e9e5b"),
    "genai": ("GenAI Foundations", "#2f6fde"),
    "sumlab": ("SumLab", "#d9822b"),
    "agentic-ai": ("Agentic AI", "#8a4fd6"),
    "finai": ("FinAI Lab", "#0f9d9a"),
    "media-ai": ("Beyond text", "#d64f8a"),
    "ai-lessons": ("Daily lessons", "#7b8190"),
}

CSS = """
.mm{margin:0 0 44px;padding:22px 22px 18px;background:var(--card);border:1px solid var(--line);border-radius:18px}
.mm h2{font-size:24px;margin:4px 0 4px}
.mm p.mm-lead{color:var(--muted);margin:0 0 14px;font-size:15px}
.mm-legend{display:flex;flex-wrap:wrap;gap:8px;margin:0 0 6px}
.mm-legend button{display:inline-flex;align-items:center;gap:6px;font:500 13px "Hanken Grotesk",system-ui,sans-serif;color:var(--ink);background:transparent;border:1px solid var(--line);border-radius:99px;padding:4px 10px;cursor:pointer}
.mm-legend button[aria-pressed="true"]{border-color:var(--ink);background:var(--soft)}
.mm-dot{width:10px;height:10px;border-radius:50%;display:inline-block;flex:none}
.mm-svg{display:block;width:100%;height:auto;margin:4px 0 0}
.mm-svg .edge{fill:none;stroke:var(--line);stroke-width:2;transition:stroke .15s,opacity .15s}
.mm-svg .node{cursor:pointer;outline:none}
.mm-svg .node rect{fill:var(--bg);stroke:var(--line);stroke-width:1.5;transition:stroke .15s,fill .15s}
.mm-svg .node text{fill:var(--ink);font:600 15px "Hanken Grotesk",system-ui,sans-serif}
.mm-svg .node text.n{fill:var(--muted);font:500 12px "JetBrains Mono",monospace}
.mm-svg .node:hover rect,.mm-svg .node:focus-visible rect{stroke:var(--accent)}
.mm-svg .node.on rect{stroke:var(--accent);stroke-width:2.5;fill:var(--soft)}
.mm-svg .edge.on{stroke:var(--accent)}
.mm-svg .dim{opacity:.22}
.mm-svg .hub circle{fill:var(--accent)}
.mm-svg .hub text{fill:#fff;font:700 16px "Hanken Grotesk",system-ui,sans-serif}
.mm-chips{display:none;flex-wrap:wrap;gap:8px;margin:10px 0 0}
.mm-chips button{font:500 14px "Hanken Grotesk",system-ui,sans-serif;color:var(--ink);background:var(--bg);border:1px solid var(--line);border-radius:10px;padding:7px 11px;cursor:pointer}
.mm-chips button.on{border-color:var(--accent);background:var(--soft)}
.mm-chips button.dim{opacity:.35}
.mm-panel{margin-top:14px;padding:16px 18px;border-radius:14px;background:var(--bg);border:1px solid var(--line)}
.mm-panel h3{margin:0 0 2px;font-size:19px}
.mm-panel .mm-hint{color:var(--muted);margin:0;font-size:15px}
.mm-panel p.b{color:var(--muted);margin:0 0 10px;font-size:15px}
.mm-group{margin:10px 0 0}
.mm-group h4{display:flex;align-items:center;gap:6px;margin:0 0 4px;font:600 13px "JetBrains Mono",monospace;text-transform:uppercase;letter-spacing:.04em;color:var(--muted)}
.mm-group ul{list-style:none;margin:0;padding:0 0 0 16px;display:grid;gap:3px}
.mm-group a{color:var(--accent);text-decoration:none;font-size:15px}
.mm-group a:hover{text-decoration:underline}
.mm-all{margin:0;padding:0;list-style:none}
@media (max-width:700px){.mm-svg{display:none}.mm-chips{display:flex}.mm{padding:18px 14px}}
""".strip()

JS = """
(function(){
  var data = JSON.parse(document.getElementById('mm-data').textContent);
  var courses = data.courses, topics = data.topics, root = document.getElementById('mm');
  var panel = document.getElementById('mm-panel'), active = null, filter = null;
  function esc(s){return String(s).replace(/[&<>"]/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c];});}
  function show(id){
    var t = topics.filter(function(x){return x.id===id;})[0]; if(!t) return;
    active = id;
    var h = '<h3>'+esc(t.title)+'</h3><p class="b">'+esc(t.blurb)+'</p>';
    Object.keys(courses).forEach(function(c){
      var ls = t.links.filter(function(l){return l.course===c;}); if(!ls.length) return;
      h += '<div class="mm-group"><h4><span class="mm-dot" style="background:'+courses[c][1]+'"></span>'+esc(courses[c][0])+'</h4><ul>';
      ls.forEach(function(l){h += '<li><a href="'+esc(l.href)+'">'+esc(l.title)+'</a></li>';});
      h += '</ul></div>';
    });
    panel.innerHTML = h;
    paint();
  }
  function paint(){
    root.querySelectorAll('[data-topic]').forEach(function(el){
      var id = el.getAttribute('data-topic');
      var t = topics.filter(function(x){return x.id===id;})[0];
      var has = !filter || t.links.some(function(l){return l.course===filter;});
      el.classList.toggle('on', id===active);
      el.classList.toggle('dim', !has);
    });
    root.querySelectorAll('[data-course]').forEach(function(b){
      b.setAttribute('aria-pressed', b.getAttribute('data-course')===filter ? 'true' : 'false');
    });
  }
  root.querySelectorAll('[data-topic]').forEach(function(el){
    el.addEventListener('click', function(e){e.preventDefault(); show(el.getAttribute('data-topic'));});
    el.addEventListener('keydown', function(e){if(e.key==='Enter'||e.key===' '){e.preventDefault(); show(el.getAttribute('data-topic'));}});
  });
  root.querySelectorAll('[data-course]').forEach(function(b){
    b.addEventListener('click', function(){var c=b.getAttribute('data-course'); filter = filter===c ? null : c; paint();});
  });
  if(location.hash.indexOf('#topic-')===0) show(location.hash.slice(7));
})();
""".strip()


def esc(s: str) -> str:
    return html.escape(str(s), quote=True)


def _lines(title: str, width: int = 16) -> list[str]:
    words, lines, cur = title.split(), [], ""
    for w in words:
        if cur and len(cur) + 1 + len(w) > width:
            lines.append(cur)
            cur = w
        else:
            cur = f"{cur} {w}".strip()
    lines.append(cur)
    return lines[:3]


def render_mindmap(site: dict) -> str:
    mm = site.get("mindmap")
    if not mm:
        return ""
    topics = mm["topics"]
    n = len(topics)
    W, H, cx, cy, rx, ry = 1000, 770, 500, 385, 405, 312
    nodes, edges = [], []
    for i, t in enumerate(topics):
        a = -math.pi / 2 + 2 * math.pi * i / n          # start at the top, go clockwise
        x, y = cx + rx * math.cos(a), cy + ry * math.sin(a)
        mx, my = cx + rx * 0.5 * math.cos(a + 0.18), cy + ry * 0.5 * math.sin(a + 0.18)
        edges.append(f'<path class="edge" data-topic="{esc(t["id"])}" d="M{cx},{cy} Q{mx:.0f},{my:.0f} {x:.0f},{y:.0f}"/>')
        lines = _lines(t["title"])
        bw, bh = 162, 30 + 19 * len(lines)
        used = [c for c in COURSES if any(l["course"] == c for l in t["links"])]
        dots = "".join(
            f'<circle cx="{x - (len(used) - 1) * 6.5 + k * 13:.0f}" cy="{y + bh / 2 - 11:.0f}" r="4.5" fill="{COURSES[c][1]}"/>'
            for k, c in enumerate(used))
        text = "".join(f'<text x="{x:.0f}" y="{y - bh / 2 + 22 + 19 * j:.0f}" text-anchor="middle">{esc(s)}</text>'
                       for j, s in enumerate(lines))
        label = f'{t["title"]}: {len(t["links"])} lessons in {len(used)} courses'
        nodes.append(
            f'<g class="node" data-topic="{esc(t["id"])}" tabindex="0" role="button" aria-label="{esc(label)}">'
            f'<title>{esc(label)}</title>'
            f'<rect x="{x - bw / 2:.0f}" y="{y - bh / 2:.0f}" width="{bw}" height="{bh}" rx="12"/>{text}{dots}</g>')
    hub = (f'<g class="hub"><circle cx="{cx}" cy="{cy}" r="62"/>'
           f'<text x="{cx}" y="{cy - 4}" text-anchor="middle">AI engineer</text>'
           f'<text x="{cx}" y="{cy + 16}" text-anchor="middle" style="font-size:12px;font-weight:500">{n} topics</text></g>')
    svg = (f'<svg class="mm-svg" viewBox="0 0 {W} {H}" role="group" aria-label="Mind map of topics">'
           + "".join(edges) + hub + "".join(nodes) + "</svg>")
    legend = "".join(
        f'<button type="button" data-course="{c}" aria-pressed="false"><span class="mm-dot" style="background:{col}"></span>{esc(name)}</button>'
        for c, (name, col) in COURSES.items())
    chips = "".join(f'<button type="button" data-topic="{esc(t["id"])}">{esc(t["title"])}</button>' for t in topics)
    # Without JavaScript the panel shows every topic with its links, so nothing is hidden.
    fallback = "".join(
        f'<li class="mm-group"><h4>{esc(t["title"])}</h4><ul>'
        + "".join(f'<li><a href="{esc(l["href"])}">{esc(COURSES[l["course"]][0])} · {esc(l["title"])}</a></li>' for l in t["links"])
        + "</ul></li>" for t in topics)
    data = json.dumps({"courses": COURSES, "topics": topics}, ensure_ascii=False).replace("</", "<\\/")
    return (
        f'<section class="mm" id="mm" aria-labelledby="mm-h">\n'
        f'<div class="kicker">Mind map</div><h2 id="mm-h">{esc(mm["title"])}</h2>'
        f'<p class="mm-lead">{esc(mm["lead"])} Tap a course below to light up the topics it covers.</p>\n'
        f'<div class="mm-legend">{legend}</div>\n{svg}\n<div class="mm-chips">{chips}</div>\n'
        f'<div class="mm-panel" id="mm-panel" aria-live="polite"><noscript><ul class="mm-all">{fallback}</ul></noscript>'
        f'<p class="mm-hint">Pick a topic to see where each course teaches it.</p></div>\n'
        f'<script type="application/json" id="mm-data">{data}</script>\n<script>{JS}</script>\n</section>\n'
    )


def mindmap_hrefs(site: dict) -> list[str]:
    return [l["href"] for t in site.get("mindmap", {}).get("topics", []) for l in t["links"]]
