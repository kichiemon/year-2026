#!/usr/bin/env python3
"""Generate the human-written parts of the archive with Gemini (Google AI).

Takes the collected numbers in data/archive.json and asks Gemini for the
month-by-month story plus a first-person intro. Output goes to
data/narrative.json so the site can stay a plain static build.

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
        "intro": {"type": "string"},
        "months": {
            "type": "object",
            "additionalProperties": {"type": "string"},
        },
        "themes": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "title": {"type": "string"},
                    "body": {"type": "string"},
                },
                "required": ["title", "body"],
            },
        },
    },
    "required": ["headline", "intro", "months", "themes"],
}

PROMPT = """You are writing the human narrative for a personal "2026 year in review"
archive built by a solo developer. Below is the raw data collected from his own
machine: an agent fleet (Hermes) session log, a cron registry, a skills library,
146 scaffolded iOS apps, 14 apps listed on his directory, five live sites and
three internal tools.

Write:
- headline: one short line (max 60 chars) that captures the year without hype.
- intro: two short paragraphs of first person plural-free prose ("I" voice) about
  what 2026 actually was: building a factory rather than individual products.
- months: one sentence per month present in the data, keyed by "YYYY-MM". Be
  specific and quote a real number from that month. Plain, dry, confident.
- themes: exactly 4 items with a short title and 2-3 sentences each. Ground every
  claim in the numbers. Themes should explain the shape of the year: the shift to
  agents, the app factory, the sites, and what measurement/instrumentation meant.

Rules: no exclamation marks, no marketing language, no "revolutionary", no
"game-changer", no bullet points inside strings, no invented facts. If a fact is
not in the data, do not state it. Write in English.

DATA:
"""


def main() -> int:
    archive = json.load(open(ARCHIVE))
    payload = {
        "stats": archive["stats"],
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
    proc = subprocess.run(
        ["gemini-api", "generate", "-m", "gemini-helium", "--stream=false", "-o", "json",
         "--stdin", "--body", json.dumps(body)],
        input=prompt, capture_output=True, text=True,
    )
    if proc.returncode != 0:
        print(proc.stderr[-2000:], file=sys.stderr)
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
