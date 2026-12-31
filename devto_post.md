---
title: "I built a 2026 archive out of my own machine's logs"
published: false
tags: devchallenge, newyearchallenge
---

*This is a submission for the [DEV New Year Challenge: Build Your 2026 Archive](https://dev.to/challenges/new-year-2026-12-30)*

## What I Built

A one-page archive of my 2026, generated from the logs my own machine had already been keeping: 5,597 agent sessions, 433,587 messages, 218,569 tool calls, 1.10B input tokens, 146 scaffolded iOS apps, 14 apps listed on my directory, 106 live cron jobs out of 150, and 437 skills.

The deliberate choice was what to leave out. 2026 was not a year of finished products — most of the 146 iOS apps I scaffolded never reached the store, and of the 14 apps on my directory, 12 are still unlisted and 2 are in App Store review. So the archive does not pretend to be a highlight reel. It records the factory: the loop that scaffolds, captures, and submits apps, and the agent fleet that has been driving it since August.

That is also why the data is not typed in by hand. Every number on the page is read out of a SQLite session database, a cron job registry, the skills directory, and the app directory by `scripts/collect.py`. If a number is wrong on the site, the collector is wrong — the prose cannot quietly disagree with the evidence.

The visual layout is a printed ledger: cream paper, ink rules, a vermilion accent, a serif display face over a mono tabular one. A year of automation should look like a filing cabinet, not a dashboard.

## Demo

Live: https://year-2026.pages.dev

Screenshots at desktop and 390px mobile width: `docs/desktop-top.png`, `docs/desktop-table.png`, `docs/mobile-top.png`.

## Code

https://github.com/kichiemon/year-2026

## How I Built It

Three scripts, no framework, no runtime dependencies.

**1. Collect.** `scripts/collect.py` opens the Hermes session database read-only (`~/.hermes/state.db`) and aggregates sessions, messages, tool calls, and tokens per month. It also reads the cron registry (`~/.hermes/cron/jobs.json`), walks the skills directory for `SKILL.md` files, reads timestamps off 146 app directories in my workspace, and scrapes my own app directory at `apps.kichiemon.dev` for names, taglines and store status. Output: `data/archive.json`.

Two things bit me during collection and are worth passing on:

- Timestamps in the session DB are epoch floats, not strings. My first `WHERE started_at >= '2026-01-01'` query returned zero rows.
- `urllib` got a 403 from Cloudflare when scraping my own site; a `curl` subprocess through the same network went through fine.

**2. Narrate (Google AI).** `scripts/narrate.py` pipes `data/archive.json` into Gemini through the `gemini-api` CLI with a JSON response schema, and asks for four things: a headline, a two-paragraph intro, one dry sentence per month quoting a real number, and four themes explaining the shape of the year. The prompt forbids invented facts and marketing language, and tells the model to write in the first person.

The result is honest about the boring parts, which is what I wanted from it. The generated month notes read like a line from a report ("Volume more than doubled in September to 134 sessions...") rather than a LinkedIn post.

I also fed Gemini the *shape* of the year, not just the totals — including the fact that 12 of the 14 directory apps are not listed — so the themes talk about the factory instead of claiming a shipping streak that did not happen.

**3. Build.** `scripts/build.py` renders `site/index.html` from both JSON files. Static HTML, one inline stylesheet, ~20 lines of JavaScript for scroll reveals. Deployed with `wrangler pages deploy` to Cloudflare Pages. The whole page is 29 KB.

A few implementation details that mattered:

- The monthly table carries a bar per month scaled to the peak month, so November (109,947 tool calls) and August (2,073) can be compared without reading digits.
- The 146 app names are rendered as a typographic wall grouped by the month each one was scaffolded — that is the only honest way to show two months of output.
- All numbers use tabular figures, and the muted label color was darkened from `#7A6F62` to `#6A6053` after a contrast check failed AA at 4.28:1.
- I cut the scroll-reveal animation after it hid the intro paragraph whenever the observer did not fire. A static archive should read with JavaScript off.

## Prize Categories

**Best use of Google AI.**

Gemini does not decorate the archive — it is the only component that turns rows into prose. The deterministic part (counting) stays in Python; the interpretive part (what the year was about) is the model's, and it is constrained to the numbers the collector produced.
