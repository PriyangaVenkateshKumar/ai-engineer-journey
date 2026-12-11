"""Builds the site's home page and the AI lessons index from site.json.

Run from the gadget-site folder:
    py tools\\build_site.py          (Windows)
    python3 tools/build_site.py     (Mac/Linux)

What it does:
  1. Writes public/index.html (the hub with one card per course).
  2. Writes public/ai-lessons/index.html (the list of daily lessons).
  3. Adds the small "All courses" button script to every page that lacks it.
  4. Checks that every link listed in site.json points to a real file.
"""
from __future__ import annotations

import html
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mindmap import CSS as MINDMAP_CSS, mindmap_hrefs, render_mindmap  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
PUBLIC = ROOT / "public"
NAV_TAG = '<script src="/assets/site.js" defer></script>'

FONTS = (
    '<link rel="preconnect" href="https://fonts.googleapis.com">\n'
    '<link href="https://fonts.googleapis.com/css2?family=Hanken+Grotesk:wght@400;500;700'
    '&family=JetBrains+Mono:wght@400;500&display=swap" rel="stylesheet">'
)

CSS = """
:root{--bg:#faf9f6;--card:#fff;--ink:#1d1d1f;--muted:#5f6368;--line:#e6e3dc;--accent:#2f6fde;--soft:#eef3fd}
@media (prefers-color-scheme:dark){:root{--bg:#16171a;--card:#1f2125;--ink:#ececec;--muted:#a0a4ab;--line:#2e3036;--accent:#7aa7ff;--soft:#22293a}}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.6 "Hanken Grotesk",system-ui,sans-serif}
main{max-width:920px;margin:0 auto;padding:56px 20px 72px}
.kicker{font:500 13px "JetBrains Mono",monospace;color:var(--accent);letter-spacing:.06em;text-transform:uppercase}
h1{font-size:clamp(30px,5vw,44px);line-height:1.12;margin:8px 0 12px}
p.lead{color:var(--muted);font-size:18px;margin:0 0 36px;max-width:680px}
.grid{display:grid;gap:16px;grid-template-columns:repeat(auto-fill,minmax(270px,1fr))}
.card{display:flex;flex-direction:column;padding:22px;background:var(--card);border:1px solid var(--line);border-radius:16px}
.card h2{font-size:20px;line-height:1.3;margin:6px 0 8px}
.card h2 a{color:inherit;text-decoration:none}
.card h2 a:hover{color:var(--accent)}
.card p{margin:0 0 14px;color:var(--muted);font-size:15px}
.card ul{list-style:none;margin:auto 0 0;padding:12px 0 0;border-top:1px solid var(--line);display:grid;gap:6px}
.card li a{color:var(--accent);text-decoration:none;font-size:15px}
.card li a:hover{text-decoration:underline}
.badge{align-self:flex-start;font:500 12px "JetBrains Mono",monospace;padding:2px 8px;border-radius:99px;background:var(--soft);color:var(--accent)}
.empty{padding:22px;border:1px dashed var(--line);border-radius:14px;color:var(--muted)}
ol.lessons{list-style:none;padding:0;margin:0;display:grid;gap:12px}
a.row{display:flex;gap:16px;align-items:flex-start;padding:16px 20px;background:var(--card);border:1px solid var(--line);border-radius:14px;color:inherit;text-decoration:none;transition:border-color .15s}
a.row:hover,a.row:focus-visible{border-color:var(--accent)}
.day{flex:none;min-width:64px;padding:6px 8px;border-radius:10px;text-align:center;background:var(--accent);color:#fff;font:700 14px "JetBrains Mono",monospace}
.row h3{margin:0 0 2px;font-size:18px;line-height:1.3}
.row p{margin:0;color:var(--muted);font-size:15px}
h2.week{font:500 13px "JetBrains Mono",monospace;color:var(--muted);text-transform:uppercase;letter-spacing:.06em;margin:28px 0 10px}
footer{margin-top:48px;color:var(--muted);font-size:14px}
footer a{color:var(--accent)}
""".strip()


def esc(s: str) -> str:
    return html.escape(s, quote=True)


def page(title: str, body: str, extra_head: str = "") -> str:
    return (
        "<!doctype html>\n<html lang=\"en\">\n<head>\n<meta charset=\"utf-8\">\n"
        "<meta name=\"viewport\" content=\"width=device-width, initial-scale=1\">\n"
        f"<title>{esc(title)}</title>\n{FONTS}\n<style>\n{CSS}\n</style>\n{extra_head}</head>\n"
        f"<body>\n<main>\n{body}\n</main>\n</body>\n</html>\n"
    )


def lesson_href(lesson: dict) -> str:
    return lesson.get("href") or f"/ai-lessons/day{int(lesson['day']):02d}/"


def lesson_label(lesson: dict) -> str:
    """Badge text: "Day 3" by default, or a custom "label" such as "Weekend 1"."""
    return lesson.get("label") or f"Day {int(lesson['day'])}"


def lesson_order(lesson: dict) -> float:
    """Sort key: "order" if given (weekend specials use e.g. 6.5), else the day number."""
    return float(lesson.get("order", lesson["day"]))


def build_hub(site: dict) -> str:
    lessons = site["ai_lessons"]["lessons"]
    cards = []
    for c in site["courses"]:
        home = f"/{c['slug']}/"
        items = list(c.get("items", []))
        if c["slug"] == "ai-lessons":
            latest = sorted(lessons, key=lesson_order)[-3:][::-1]
            items = [{"title": f"{lesson_label(l)} · {l['title']}", "href": lesson_href(l)} for l in latest]
            badge = f"{len(lessons)} lesson{'s' if len(lessons) != 1 else ''} so far" if lessons else "First lessons coming soon"
        else:
            badge = "Live" if c.get("status") == "live" else c.get("status", "")
        links = "".join(f'<li><a href="{esc(i["href"])}">{esc(i["title"])}</a></li>' for i in items)
        cards.append(
            f'<article class="card"><span class="badge">{esc(badge)}</span>'
            f'<div class="kicker" style="margin-top:12px">{esc(c["kicker"])}</div>'
            f'<h2><a href="{home}">{esc(c["title"])}</a></h2><p>{esc(c["blurb"])}</p>'
            + (f"<ul>{links}</ul>" if links else f'<ul><li><a href="{home}">Open</a></li></ul>')
            + "</article>"
        )
    # Old SumLab deep links looked like https://my-useful-gadget.web.app/#p03.
    # SumLab now lives at /sumlab/, so send any old #hash link there.
    redirect = (
        "<script>if(location.hash&&location.hash.length>1)"
        "location.replace('/sumlab/'+location.hash);</script>\n"
    )
    body = (
        '<div class="kicker">AI engineering · learning in public</div>\n'
        f"<h1>{esc(site['site_title'])}</h1>\n"
        f'<p class="lead">{esc(site["tagline"])}</p>\n'
        + render_mindmap(site)
        + f'<section class="grid">\n' + "\n".join(cards) + "\n</section>\n"
        "<footer>New lessons are added here as I learn them.</footer>"
    )
    return page(site["site_title"], body, redirect + f"<style>\n{MINDMAP_CSS}\n</style>\n")


def build_lessons(site: dict) -> str:
    cfg = site["ai_lessons"]
    lessons = sorted(cfg["lessons"], key=lesson_order)
    parts = [
        '<div class="kicker"><a href="/" style="color:inherit">All courses</a> · 26-week plan</div>',
        f"<h1>{esc(cfg['title'])}</h1>",
        f'<p class="lead">{esc(cfg["lead"])}</p>',
    ]
    res = cfg.get("resources", [])
    if res:
        parts.append('<h2 class="week">Plan, labs and downloads</h2>')
        parts.append('<ol class="lessons">')
        for r in res:
            parts.append(
                f'<li><a class="row" href="{esc(r["href"])}"><span class="day">{esc(r.get("label", "Open"))}</span>'
                f'<div><h3>{esc(r["title"])}</h3><p>{esc(r.get("summary", ""))}</p></div></a></li>'
            )
        parts.append("</ol>")
    if not lessons:
        parts.append('<div class="empty">The first lessons will appear here soon.</div>')
    week = None
    for l in lessons:
        w = l.get("week")
        if w != week:
            if week is not None:
                parts.append("</ol>")
            week = w
            parts.append(f'<h2 class="week">Week {esc(str(w))}</h2>' if w else "")
            parts.append('<ol class="lessons">')
        parts.append(
            f'<li><a class="row" href="{esc(lesson_href(l))}"><span class="day">{esc(lesson_label(l))}</span>'
            f'<div><h3>{esc(l["title"])}</h3><p>{esc(l.get("summary", ""))}</p></div></a></li>'
        )
    if lessons:
        parts.append("</ol>")
    return page(f"{cfg['title']} · All lessons", "\n".join(parts))


def add_nav_everywhere() -> int:
    added = 0
    for f in PUBLIC.rglob("*.html"):
        t = f.read_text(encoding="utf-8")
        if NAV_TAG in t or f == PUBLIC / "index.html":
            continue
        i = t.lower().rfind("</body>")
        if i == -1:
            continue
        f.write_text(t[:i] + NAV_TAG + "\n" + t[i:], encoding="utf-8")
        added += 1
    return added


def target_exists(href: str) -> bool:
    path = href.split("#")[0].split("?")[0].strip("/")
    p = PUBLIC / path
    return (p / "index.html").exists() or p.with_suffix(".html").exists() or (p.is_file())


def main() -> int:
    site = json.loads((ROOT / "site.json").read_text(encoding="utf-8"))
    (PUBLIC / "index.html").write_text(build_hub(site), encoding="utf-8")
    (PUBLIC / "ai-lessons").mkdir(exist_ok=True)
    (PUBLIC / "ai-lessons" / "index.html").write_text(build_lessons(site), encoding="utf-8")
    n = add_nav_everywhere()

    hrefs = [f"/{c['slug']}/" for c in site["courses"]]
    hrefs += [i["href"] for c in site["courses"] for i in c.get("items", [])]
    hrefs += [lesson_href(l) for l in site["ai_lessons"]["lessons"]]
    hrefs += [r["href"] for r in site["ai_lessons"].get("resources", [])]
    hrefs += mindmap_hrefs(site)
    missing = [h for h in hrefs if h.startswith("/") and not target_exists(h)]

    print(f"Built public/index.html and public/ai-lessons/index.html ({len(site['ai_lessons']['lessons'])} lessons).")
    print(f"Added the 'All courses' button to {n} page(s).")
    if missing:
        print("MISSING pages (fix before deploying):")
        for h in missing:
            print("  ", h)
        return 1
    print("All links in site.json point to real pages. Ready to deploy.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
