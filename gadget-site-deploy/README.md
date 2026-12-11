# My AI learning website (my-useful-gadget.web.app)

Live site: https://my-useful-gadget.web.app/

This folder is the whole website. Firebase Hosting serves everything inside `public/`.

## What is where

| Web address | Folder | What it is |
|---|---|---|
| `/` | `public/index.html` | Home page (hub). One card per course. **Built from `site.json`, don't edit by hand.** |
| `/sumlab/` | `public/sumlab/` | SumLab part 1. Parts 2 and 3 are `/sumlab/part2/` and `/sumlab/part3/`. Zips are in the same folder. |
| `/python-ai/` | `public/python-ai/` | Python for AI course home. Modules at `/python-ai/module1/` to `/python-ai/module6/`. |
| `/genai/` | `public/genai/` | GenAI Foundations course (chapters `/genai/ch01/` to `/genai/ch09/`). |
| `/agentic-ai/` | `public/agentic-ai/` | Agentic AI and Advanced Agents course (chapters `/agentic-ai/chNN/`). |
| `/ai-lessons/` | `public/ai-lessons/` | Daily AI Engineer lessons. Each day goes in `public/ai-lessons/dayNN/index.html`. Weekend projects are `weekend01/`, `weekend01-deep-dive/`, `weekend01-day2/`. Also `curriculum/`, `labs/` and `downloads/` (lab zips and notebooks). The list page is built from `site.json`. |
| `/assets/site.js` | `public/assets/` | The small "All courses" button shown at the bottom left of every page. |

Old addresses still work: `/part2/`, `/part3/` and `/sumlab-partN.zip` forward to their new home under `/sumlab/` (see `redirects` in `firebase.json`), and old SumLab links like `/#p03` jump to `/sumlab/#p03`.

## Naming rules (so new things drop in without reshuffling)

- One folder per course, lowercase with dashes: `/sumlab/`, `/python-ai/`, `/ai-lessons/`, later maybe `/rag-lab/` or `/agents-lab/`.
- Each page is a folder with an `index.html` inside, so the address has no `.html` on the end.
- Daily lessons use two-digit day numbers: `day01`, `day02`, ... `day99`. Weekend specials: `weekend01`, `weekend02`.
- Never rename or delete a folder that is already live. If you must move one, add a redirect in `firebase.json` from the old address to the new one.

## Add a new daily lesson (about 2 minutes)

1. Save the lesson page as `public/ai-lessons/day02/index.html` (use the next day number).
2. Open `site.json` and add an entry to `ai_lessons.lessons`:

   ```json
   {"day": 2, "week": 1, "title": "Typed config with Pydantic", "summary": "Settings you can trust: dataclasses vs Pydantic, .env files, validation errors."}
   ```

   The address `/ai-lessons/day02/` is worked out from the day number. Add `"href"` only if the page lives somewhere else.

   Weekend specials and deep dives: give them `"label"` (the badge text, e.g. `"Weekend 1"` or `"Deep dive"`), `"order"` (where they sort, e.g. `1.2` puts it after Day 1) and `"href"`. Extra links at the top of the lessons page (curriculum, labs) go in `ai_lessons.resources` as `{label, title, summary, href}`.
3. Rebuild the home page and lesson list (Command Prompt, inside this folder):

   ```
   py tools\build_site.py
   ```

   It also adds the "All courses" button to the new page and tells you if any link in `site.json` points to a missing page.
4. Deploy (see below).

## Add a whole new course

1. Put it in `public/<course-name>/index.html` (plus sub-folders for its parts).
2. Add a card to `courses` in `site.json` with `slug` (the folder name), `title`, `kicker`, `blurb`, `status` and up to 3 `items` (quick links).
3. Run `py tools\build_site.py`, then deploy.

## Deploy

From this folder in Command Prompt:

```
firebase deploy --only hosting --project my-useful-gadget
```

If Firebase says you're not logged in, run `firebase login` once and try again.

Then open https://my-useful-gadget.web.app/ and click through. If something looks wrong, Firebase console → Hosting → Release history → "Roll back" restores the previous version in one click.

## Mind map on the home page

The "How everything connects" map at the top of the hub comes from `mindmap` in `site.json`
(14 topics, each with links into every course). When you add a chapter, add a link to the
matching topic there, then run `py tools\build_site.py`. Course names and colours are in
`tools/mindmap.py` (`COURSES`).
