"""Insert the Supervised ML card into gadget-site/site.json right after python-ai, renumber later steps, set finai live.
Usage (from gadget-site):  py <path>\\add_card.py site.json <path>\\card.json   (safe to run twice)"""
import json, re, sys
site_path, card_path = sys.argv[1], sys.argv[2]
site = json.load(open(site_path, encoding="utf-8"))
card = json.load(open(card_path, encoding="utf-8"))
courses = [c for c in site["courses"] if c.get("slug") != card["slug"]]
i = next(k for k, c in enumerate(courses) if c.get("slug") == "python-ai") + 1
courses.insert(i, card)
step = 1
for c in courses:
    m = re.match(r"Step \d+ ", c.get("kicker", ""))
    if m:
        c["kicker"] = f"Step {step} " + c["kicker"][m.end():]
        step += 1
    if c.get("slug") == "finai":
        c["status"] = "live"
site["courses"] = courses
json.dump(site, open(site_path, "w", encoding="utf-8"), indent=2, ensure_ascii=False)
print([c.get("kicker") for c in courses])
