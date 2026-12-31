# 2026 — a year on my machine

A personal archive of 2026, built by scraping my own machine.

**Live:** https://year-2026.pages.dev

## What is in here

| Path | What it is |
| --- | --- |
| `scripts/collect.py` | Reads the Hermes session database, the cron registry, the skills directory, the DailyApps workspace and `apps.kichiemon.dev`. Writes `data/archive.json`. |
| `scripts/narrate.py` | Sends `data/archive.json` to Gemini, which drafts the headline, dek and intro with `{placeholder}` counts. Writes `data/narrative.json`. |
| `scripts/build.py` | Renders `site/index.html` from both JSON files. Static, no framework, no build step at runtime. |
| `data/` | The two generated JSON files. Committed so the site is reproducible without the source machine. |
| `site/index.html` | The whole archive: one file, one stylesheet, ~20 lines of JavaScript. |

## The numbers

- 5,612 agent sessions, 434,920 messages, 219,263 tool calls
- 1.11B input tokens, 103.3M output tokens
- 147 iOS apps scaffolded, 14 listed on the app directory, 2 of them live on the App Store (7 live across the developer account, read from the iTunes lookup API)
- 150 cron jobs registered, 106 enabled
- 437 skills, 86 repositories

## Reproducing

```sh
python3 scripts/collect.py                 # needs the local Hermes + workspace layout
GEMINI_API_KEY=... python3 scripts/narrate.py
python3 scripts/build.py
```

Nothing in `data/narrative.json` is hand-edited prose about numbers. If a number
is wrong, the collector is wrong.

## Deploy

```sh
wrangler pages deploy site --project-name=year-2026
```

## License

MIT for the code. The numbers are mine.
