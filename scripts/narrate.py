#!/usr/bin/env python3
"""Generate the human-written parts of the archive with Gemini (Google AI).

Takes the collected numbers in data/archive.json and asks Gemini for the
headline, dek and first-person intro, with `{placeholder}` counts that build.py
fills from the archive. Output goes to data/narrative.json.

Run:  GEMINI_API_KEY=... python3 scripts/narrate.py
"""
from __future__ import annotations

import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ARCHIVE = os.path.join(HERE, "data", "archive.json")
OUT = os.path.join(HERE, "data", "narrative.json")

SCHEMA = {
    "type": "object",
    "properties": {
        "headline": {"type": "string"},
        "dek": {"type": "string"},
        "intro": {"type": "array", "items": {"type": "string"}},
        "months": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {"month": {"type": "string"}, "line": {"type": "string"}},
                "required": ["month", "line"],
            },
        },
    },
    "required": ["headline", "dek", "intro", "months"],
}

# build.py fills these placeholders from the archive, so the prose can never
# disagree with the counts
PLACEHOLDERS = {
    "scaffolded": "iOS apps scaffolded this year",
    "listed": "apps listed on the developer's directory page",
    "live_in_dir": "of those listed apps, how many are live on the App Store",
    "live": "apps live on the App Store under the developer account",
    "live_2026": "of the live apps, how many were released in 2026",
    "in_review": "directory apps currently in App Store review",
}

PROMPT = """You are writing the lead copy for a personal "2026 archive" page built
by a solo developer. The page itself is a data book: below the lead, every number
is rendered from a collector, and the lead must not restate the tables.

Write:
- headline: one short line, at most 70 characters, that names the outcome of the
  year without hype. Use the {live_in_dir} and {scaffolded} placeholders where the
  counts belong.
- dek: one sentence, max 40 words, that tells who shipped what and when.
- intro: exactly three short paragraphs in the first person. First paragraph: how
  the year started and what changed. Second: what is live now and where the
  directory statuses come from. Third: what the machine numbers below are for.
- Never state a number yourself: use the placeholders.
- months: one entry for every month in the data, keeping the month keys exactly
  as given ("2026-08"). "line" is one sentence of at most 18 words, first person,
  that says what changed that month compared with the one before. Write no digits
  at all in "line": the counts are printed in the table beside it, so describe
  the shape instead (a month that barely ran, the month the loop started, a
  month that doubled).

Placeholders available: """ + json.dumps(PLACEHOLDERS, indent=2) + """

Rules: no exclamation marks, no marketing language, no hype adjectives, no
em dashes stacked as list separators, no invented facts, English only.

DATA:
"""


def main() -> int:
    archive = json.load(open(ARCHIVE))
    payload = {
        "stats": archive["stats"],
        "coverage": archive.get("coverage"),
        "months": archive["months"],
        "daily_apps": [{"month": m["month"], "count": len(m["apps"])} for m in archive["daily_apps"]],
        "app_directory": archive["app_directory"],
        "sites": archive["sites"],
        "tools": archive["tools"],
    }
    body = {
        "response_format": {
            "type": "text",
            "mime_type": "application/json",
            "schema": SCHEMA,
        },
        "store": False,
    }
    prompt = PROMPT + json.dumps(payload, ensure_ascii=False, indent=2)
    model = os.environ.get("GEMINI_MODEL", "gemini-4-neon")
    for attempt in range(2):
        proc = subprocess.run(
            ["gemini-api", "generate", "-m", model, "--stream=false", "-o", "json",
             "--stdin", "--body", json.dumps(body)],
            input=prompt, capture_output=True, text=True,
        )
        if proc.returncode == 0:
            break
        print(proc.stdout[-800:] or proc.stderr[-800:], file=sys.stderr)
        if attempt == 1:
            return proc.returncode

    raw = proc.stdout
    # `--stream=false -o json` returns steps[] with model_output text
    text = raw
    try:
        obj = json.loads(raw)
        chunks = []
        for step in obj.get("steps", []):
            if step.get("type") == "model_output":
                for c in step.get("content", []):
                    if c.get("type") == "text":
                        chunks.append(c["text"])
        if chunks:
            text = "".join(chunks)
    except json.JSONDecodeError:
        pass

    text = text.strip()
    if text.startswith("```"):
        text = text.split("```", 2)[1]
        text = text[text.find("{"):]
    narrative = json.loads(text)
    with open(OUT, "w") as f:
        json.dump(narrative, f, ensure_ascii=False, indent=2)
    print("wrote", OUT)
    print(narrative["headline"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
