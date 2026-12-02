# Lesson template (use for every day)

Every day produces three things, all in this repo:

| Output | Path | What it is for |
| --- | --- | --- |
| Lesson page | `docs/lessons/dayNN.html` | The interactive read: diagrams, animations, sliders, quiz. Served by GitHub Pages. |
| Notebook | `notebooks/weekWW/dayNN_<slug>.ipynb` | Theory and runnable code interleaved, Colab-ready. Copy from [`lesson_notebook_template.ipynb`](lesson_notebook_template.ipynb). |
| Lab code | `weekly/weekWW-<project>/` | Today's piece of the weekly project, with pytest tests. |

Plus a row in the Notion Daily Log, linking the page and the notebook.

---

## Structure

```
📅 Day N · <Topic>                              ⏱ 2h (60 theory / 60 hands-on)
Week W of 26 · Phase X  [progress bar]          [Open in Colab] [Lesson page]

0. Overview
   - Learning objectives: "By the end you can…" (3–5 bullets, each testable)
   - Prerequisites (which earlier days this builds on)
   - Recall warm-up: 2 questions from 1, 3 and 7 days ago
   - References (the 2–4 best sources for today)

PART 1 · THEORY (60 min)
1. 🎯 Why it matters: a real product scenario, a different domain each week
2. 🧠 Intuition first: analogy from everyday life AND from full-stack engineering
   - Diagram 1 (animated if it moves)
   - Jargon buster for every new word
3. 🔬 How it works: step by step
   - Diagram 2
   - Light math, shown visually and explained in words
   - 2–3 worked examples: tiny → realistic → at scale
   - Comparison table (X vs Y vs Z: when to use each, cost, latency, risk)
4. 🏦 Case study: one realistic scenario worked end to end, with numbers
5. 🎥 Watch / see: 1–3 videos or interactive visuals, with what to look for
6. ✅ Quick check: 3–5 questions with explained answers

PART 2 · HANDS-ON (60 min)
7. 🛠 Lab: one piece of this week's project
   - Goal and files
   - Setup (keys from env or Colab secrets; DRY_RUN fake client when no key)
   - Step-by-step code, every non-obvious line commented
   - Observation after each output: "what to notice"
   - Expected output
   - The 3 most likely errors, why, and the fix
   - Level-ups (2–3)
   - pytest (from Week 13 also an eval script)
   - Cost of the lab

PART 3 · WRAP-UP
8. 🚀 Production lens: cost, latency, reliability, security, PII, monitoring
9. 🔧 Break it on purpose (every few lessons): a buggy version to debug
10. 📝 Recap: 5 bullets
11. 📚 Assignment: one graded-style task with acceptance criteria
12. 📖 Post-read: one deeper article, paper section or source file, with why
13. 💾 Commit message
14. ⌨️ Next commands: quiz me · go deeper · project brief · menu
15. One genuine line of encouragement tied to what was built today
```

## Depth checklist (tick before publishing)

- [ ] At least 2 diagrams, at least 1 interactive or animated
- [ ] Every new term has a jargon buster
- [ ] At least 1 bridge to full-stack knowledge (REST, SQL, K8s, React, CI/CD)
- [ ] At least 1 comparison table with "when NOT to use it"
- [ ] A case study with real numbers (tokens, dollars, milliseconds, accuracy)
- [ ] The notebook runs top to bottom in Colab with no key (DRY_RUN) and with a key
- [ ] Each code cell is followed by a short "what to notice" note
- [ ] Lab tests pass with a fake client (no network, no cost)
- [ ] Cost estimate for the lab
- [ ] Quiz answers explained, not just marked
- [ ] Assignment has clear acceptance criteria
- [ ] Post-read and references link to primary sources (docs, papers, source code)
- [ ] Lesson added to `docs/index.html`, the README table and the Notion Daily Log

## Writing rules

- Plain English, short paragraphs, one idea at a time. Break any run of more than 5 paragraphs with a diagram, example or question.
- Intuition, then a little math, then code.
- Build from scratch first, then show the framework version and what it hides.
- Synthetic or public data only.
- Original writing. Link to sources rather than copying them.
