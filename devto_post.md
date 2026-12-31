---
title: "I built a 2026 archive out of my own machine's logs"
published: true
tags: devchallenge, newyearchallenge, ai, showdev
---

*This is a submission for the [DEV New Year Challenge: Build Your 2026 Archive](https://dev.to/challenges/new-year-2026-12-30)*

## What I Built

A one-page archive of my 2026, generated from the logs my own machine had already been keeping: 5,623 agent sessions, 435,249 messages, 219,421 tool calls, 1.11B input tokens, 147 scaffolded iOS apps, 14 apps listed on my directory, 107 live cron jobs out of 150, and 441 skills.

The deliberate choice was what to leave out. 2026 was not a year of finished products — of the 147 iOS apps I scaffolded, 2 are on the App Store, 1 is in review and 11 of the 14 directory entries are not listed. Seven apps are live on the developer account in total; five of those shipped in 2026 and two predate the loop. So the archive does not pretend to be a highlight reel. It records the factory: the loop that scaffolds, captures, and submits apps, and the agent fleet that has been driving it since August.

That is also why the data is not typed in by hand. Every number on the page is read out of a SQLite session database, a cron job registry, the skills directory, and the app directory by `scripts/collect.py`. If a number is wrong on the site, the collector is wrong — the prose cannot quietly disagree with the evidence.

The visual layout is a printed ledger: cream paper, ink rules, a vermilion accent, a serif display face over a mono tabular one. A year of automation should look like a filing cabinet, not a dashboard.

## Demo

Live: https://year-2026.pages.dev

Screenshots at desktop and 390px mobile width: `docs/desktop-top.png`, `docs/desktop-table.png`, `docs/mobile-top.png`.

![The archive at desktop width](https://raw.githubusercontent.com/kichiemon/year-2026/main/docs/desktop-top.png)

![The directory table with live App Store status](https://raw.githubusercontent.com/kichiemon/year-2026/main/docs/desktop-table.png)

![The archive at 390px](https://raw.githubusercontent.com/kichiemon/year-2026/main/docs/mobile-top.png)

## Code

https://github.com/kichiemon/year-2026

## How I Built It

Three scripts, no framework, no runtime dependencies.

**1. Collect.** `scripts/collect.py` opens the Hermes session database read-only (`~/.hermes/state.db`) and aggregates sessions, messages, tool calls, and tokens per month. It also reads the cron registry (`~/.hermes/cron/jobs.json`), walks the skills directory for `SKILL.md` files, reads timestamps off 147 app directories in my workspace, and scrapes my own app directory at `apps.kichiemon.dev` for names, taglines and store status. Output: `data/archive.json`.

Two things bit me during collection and are worth passing on:

- Timestamps in the session DB are epoch floats, not strings. My first `WHERE started_at >= '2026-01-01'` query returned zero rows.
- `urllib` got a 403 from Cloudflare when scraping my own site; a `curl` subprocess through the same network went through fine.

**2. Narrate (Google AI).** `scripts/narrate.py` pipes `data/archive.json` into Gemini through the `gemini-api` CLI with a JSON response schema and asks for a headline, a deck, a three-paragraph first-person intro, and one line per month that says what changed since the month before. The prompt forbids invented facts and marketing language, and it forbids the model from typing any count at all: where a number belongs it has to emit a placeholder such as `{live_in_dir}` or `{scaffolded}`, which `build.py` fills from the archive. The month lines are forbidden from containing digits at all — the counts sit in the table next to them — so the model can only describe shape: a month that barely ran, the month the loop started, the month that doubled.

Gemini's draft was the start, not the finished copy (the committed run used the free-tier `gemini-4-hydrogen`; the default model was rate-limited at zero tokens per minute on the free plan). What survived into the live page is a headline, a deck and three short paragraphs; everything it wrote that only restated a number the page already shows was cut. The section that explains the site's methods was also trimmed to what is actually true of the build.

**3. Build.** `scripts/build.py` renders `site/index.html` from both JSON files. Static HTML, one inline stylesheet, no runtime dependencies. Deployed with `wrangler pages deploy` to Cloudflare Pages. The whole page is 30 KB.

A few implementation details that mattered:

- The monthly table carries a bar per month scaled to the peak month, so November (109,947 tool calls) and August (2,073) can be compared without reading digits.
- The 147 app names are rendered as a typographic wall grouped by the month each one was scaffolded — that is the only honest way to show two months of output.
- All numbers use tabular figures, and the muted label color was darkened from `#7A6F62` to `#6A6053` after a contrast check failed AA at 4.28:1.
- I cut the scroll-reveal animation after it hid the intro paragraph whenever the observer did not fire. A static archive should read with JavaScript off.

## Second pass: cutting the AI out of the layout

The first version was a 2×5 grid of ten big numbers, a drop cap, and four "themes" cards — an annual report costume. A critic read it back and put the problem plainly: throughput numbers were shouting, while the outcome (147 scaffolded, 14 listed, 2 live) was whispering in a paragraph. The prose also repeated the same totals three times, in the ledger, in the month notes and again in the themes.

So the page was rebuilt around the outcome the first version only hinted at. The headline now reads "2 of 147 apps are live on the App Store." and under it is a three-row funnel — scaffolded, listed, live — with every number drawn from `data/archive.json` and every bar scaled to the same 147. The month notes and the themes are gone: both were Gemini text that said, in longer form, what the table already shows. Machine activity is now labelled as activity, placed below the directory table, and given a smaller strip instead of ten equal cells.

What is left is mostly facts and artifacts: the 14 directory entries with their real Japanese taglines and their App Store status, the 7 live apps with release dates read from the Store, the 147 app names grouped by the month they were scaffolded, and the sites and tools that were still running on December 31. The font list also dropped from three families to two, and the drop cap went with the stat grid.

## Correction: the status strings were stale

The first publish claimed zero apps live on the App Store, because the app directory at `apps.kichiemon.dev` still said "in review" for Caffeinely and "not listed" for SudokuFlow. Both had been on sale since November. The status labels were hand-typed Japanese strings in a build script (`build_app_lps.py`) that nobody re-ran.

The fix is a small module that asks the public iTunes lookup API who this developer account has live (`artistId 1163471139`), cached for six hours, and matches bundle ids to directory slugs. That now feeds both the directory page and the archive funnel, so the two pages cannot disagree with the Store again. Seven apps are live; the directory was wrong about two of them, and the archive was wrong about all seven.

## Prize Categories

**Best use of Google AI.**

Gemini writes the lead copy through `scripts/narrate.py`, which is called with the collected JSON and a response schema. The split of work is deliberate. The deterministic part (counting, ranking, App Store status lookup) stays in Python so anyone can audit it; the interpretive part (which outcome the year is really about, and how to say it in three paragraphs) is the model's.

It is constrained twice. The model may not type a number — only `{placeholder}` tokens that the build resolves from `data/archive.json`, and zero digits in the month lines — and the prompt forbids invented facts and marketing language. It runs twice over: once for the lead copy, and once for the five month readings that sit under the activity table, which are pure interpretation of numbers already printed above them.

The draft is then edited by hand. Both halves are in the repo: `narrate.py` regenerates the draft, and `data/narrative.json` is the committed result.

![The five month lines Gemini wrote, sitting under the table they were written from](https://raw.githubusercontent.com/kichiemon/year-2026/main/docs/desktop-months.png)
