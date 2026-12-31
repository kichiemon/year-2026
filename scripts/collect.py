#!/usr/bin/env python3
"""Collect 2026 build data from this machine into data/archive.json.

Everything here is read from local sources: the Hermes session database,
the cron job registry, the skills directory, the DailyApps workspace, and
the public app directory at apps.kichiemon.dev.

Run:  python3 scripts/collect.py
"""
from __future__ import annotations

import collections
import datetime as dt
import json
import os
import re
import sqlite3
import subprocess
import sys

# Live/not-live on the App Store comes from the iTunes lookup API, not from the
# directory's hand-typed status strings (those go stale: two apps were listed
# while the directory still said "in review").
sys.path.insert(0, os.path.join(os.path.expanduser("~"), ".hermes", "scripts"))
from app_store_live import live_apps, match_slug  # noqa: E402

HOME = os.path.expanduser("~")
HERMES = os.path.join(HOME, ".hermes")
DAILYAPPS = os.path.join(HOME, "repo/github.com/kichiemon/DailyApps")
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "archive.json")


def hermes_activity():
    db = os.path.join(HERMES, "state.db")
    con = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
    rows = con.execute(
        "select started_at, message_count, tool_call_count, input_tokens, output_tokens "
        "from sessions"
    ).fetchall()
    con.close()

    buckets = collections.defaultdict(lambda: {"sessions": 0, "messages": 0, "tool_calls": 0,
                                               "input_tokens": 0, "output_tokens": 0})
    for ts, msg, tools, tin, tout in rows:
        if not ts:
            continue
        d = dt.datetime.fromtimestamp(ts)
        if d.year != 2026:
            continue
        b = buckets[d.strftime("%Y-%m")]
        b["sessions"] += 1
        b["messages"] += msg or 0
        b["tool_calls"] += tools or 0
        b["input_tokens"] += tin or 0
        b["output_tokens"] += tout or 0

    months = [dict(month=m, **v) for m, v in sorted(buckets.items())]
    totals = {k: sum(m[k] for m in months) for k in
              ("sessions", "messages", "tool_calls", "input_tokens", "output_tokens")}
    return months, totals


def coverage():
    """First and last day the session log actually covers (the DB starts mid-year)."""
    db = os.path.join(HERMES, "state.db")
    con = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
    lo, hi = con.execute("select min(started_at), max(started_at) from sessions").fetchone()
    con.close()
    f = lambda ts: dt.datetime.fromtimestamp(ts).date().isoformat()
    return {"first": f(lo), "last": f(hi)}


def cron_fleet():
    path = os.path.join(HERMES, "cron", "jobs.json")
    raw = json.load(open(path))
    jobs = raw["jobs"] if isinstance(raw, dict) else raw
    return {"total": len(jobs), "enabled": sum(1 for j in jobs if j.get("enabled"))}


def skill_count():
    n = 0
    for root in (os.path.join(HERMES, "skills"), os.path.join(HERMES, "plugins")):
        for _dirpath, _dirnames, files in os.walk(root):
            n += sum(1 for f in files if f == "SKILL.md")
    return n


def daily_apps():
    by_month = collections.defaultdict(list)
    for name in sorted(os.listdir(DAILYAPPS)):
        p = os.path.join(DAILYAPPS, name)
        if not os.path.isdir(p):
            continue
        m = dt.datetime.fromtimestamp(os.path.getmtime(p)).strftime("%Y-%m")
        by_month[m].append(name)
    return [{"month": m, "apps": apps} for m, apps in sorted(by_month.items())]


def app_directory():
    """Scrape the public app directory: title, tagline, status."""
    url = "https://apps.kichiemon.dev"
    try:
        html = subprocess.run(["curl", "-sfL", "--max-time", "20", url],
                              capture_output=True, text=True, check=True).stdout
    except Exception:
        return []
    item = re.compile(
        r'<span class="n">(?P<name>[^<]+)</span>'
        r'<span class="t">(?P<tagline>[^<]+)</span>'
        r'<span class="s">(?P<status>.*?)</span>'
    )
    entries = [m.groupdict() for m in item.finditer(html)]
    for e in entries:
        # the status cell can wrap its label in <a> once an app is live
        e["status"] = re.sub(r"<[^>]+>", "", e["status"]).strip()
    live = live_apps()
    for e in entries:
        hit = match_slug(live, e["name"].lower())
        if hit:
            e["status"] = "App Store で配信中"
            e["status_en"] = "Live on the App Store"
            e["store_url"] = hit["url"]
            e["version"] = hit["version"]
            e["released"] = hit["released"]
        else:
            e["status_en"] = "App Store 審査中" if "審査" in e["status"] else "Not on the App Store"
    return entries


def repo_count():
    root = os.path.join(HOME, "repo/github.com/kichiemon")
    return sum(1 for d in os.listdir(root) if os.path.isdir(os.path.join(root, d)))


def main():
    months, totals = hermes_activity()
    apps = daily_apps()
    archive = {
        "year": 2026,
        "generated_at": dt.datetime.now().isoformat(timespec="seconds"),
        "stats": {
            "agent_sessions": totals["sessions"],
            "agent_messages": totals["messages"],
            "tool_calls": totals["tool_calls"],
            "input_tokens": totals["input_tokens"],
            "output_tokens": totals["output_tokens"],
            "cron_jobs": cron_fleet(),
            "skills": skill_count(),
            "apps_scaffolded": sum(len(a["apps"]) for a in apps),
            "repos": repo_count(),
        },
        "coverage": coverage(),
        "months": months,
        "daily_apps": apps,
        "app_directory": app_directory(),
        "app_store": sorted(live_apps(), key=lambda a: a["released"], reverse=True),
        "sites": [
            {"name": "codesnavi.com", "what": "A Japanese savings and points site, published by a fully scheduled pipeline.",
             "url": "https://codesnavi.com"},
            {"name": "hawaii-pocket.com", "what": "A Hawaii travel site with affiliate links and a measured RUM pipeline.",
             "url": "https://hawaii-pocket.com"},
            {"name": "pqc.observer", "what": "Post-quantum cryptography news and explainers, with its own posting agent.",
             "url": "https://pqc.observer"},
            {"name": "dencho-rename", "what": "A browser tool that renames Japanese e-invoice PDFs for bookkeeping.",
             "url": "https://dencho-rename.pages.dev"},
            {"name": "apps.kichiemon.dev", "what": "The directory for every iOS app I ship.",
             "url": "https://apps.kichiemon.dev"},
        ],
        "tools": [
            {"name": "simshot", "what": "Capture App Store screenshots straight from the iOS Simulator via simctl."},
            {"name": "asc-cli / ascx", "what": "Command line access to App Store Connect for listings, IAP and reviews."},
            {"name": "AppFactory", "what": "A template and skill kit that scaffolds, builds and submits iOS apps in a loop."},
        ],
    }
    with open(OUT, "w") as f:
        json.dump(archive, f, ensure_ascii=False, indent=2)
    print(json.dumps(archive["stats"], indent=2))
    print("wrote", OUT)


if __name__ == "__main__":
    main()
