#!/usr/bin/env python3
"""Render site/index.html from data/archive.json + data/narrative.json.

Static output, no build step, no dependencies. Run after collect.py/narrate.py.

Design: Data book (数字の台帳) — the page leads with what shipped, and puts
machine activity (sessions, tokens) underneath as cause, not achievement.
"""
from __future__ import annotations

import html
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ARCHIVE = json.load(open(os.path.join(ROOT, "data", "archive.json")))
NARR = json.load(open(os.path.join(ROOT, "data", "narrative.json")))
OUT = os.path.join(ROOT, "site", "index.html")

MONTH_NAMES = ["January", "February", "March", "April", "May", "June", "July",
               "August", "September", "October", "November", "December"]

STATUS_EN = {
    "現在ストア未掲載": "Not on the App Store",
    "App Store 審査中": "In review",
}


def n(v: int) -> str:
    return f"{v:,}"


def short(v: int) -> str:
    if v >= 1_000_000_000:
        return f"{v / 1_000_000_000:.2f}B"
    if v >= 1_000_000:
        return f"{v / 1_000_000:.1f}M"
    if v >= 1_000:
        return f"{v / 1_000:.1f}k"
    return str(v)


def month_label(m: str) -> str:
    y, mo = m.split("-")
    return f"{MONTH_NAMES[int(mo) - 1]} {y}"


def day_label(iso: str) -> str:
    y, mo, d = iso.split("-")
    return f"{int(d)} {MONTH_NAMES[int(mo) - 1]}"


def esc(s) -> str:
    return html.escape(str(s))


stats = ARCHIVE["stats"]
months = ARCHIVE["months"]
peak = max(m["tool_calls"] for m in months) or 1

dir_apps = ARCHIVE["app_directory"]
in_review = [a for a in dir_apps if a["status_en"] == "App Store 審査中"]
live_in_dir = [a for a in dir_apps if a["status_en"] == "Live on the App Store"]
not_listed = [a for a in dir_apps if a["status_en"] == "Not on the App Store"]
app_store = ARCHIVE["app_store"]
live = len(app_store)
live_2026 = [a for a in app_store if a["released"].startswith("2026")]
scaffolded = stats["apps_scaffolded"]

# --- the funnel: what happened to the apps, computed from the archive
funnel_src = [
    (scaffolded, "iOS apps scaffolded", "Nov–Dec"),
    (len(dir_apps), "listed on apps.kichiemon.dev", ""),
    (len(live_in_dir), "live on the App Store",
     "— " + ", ".join(a["name"] for a in live_in_dir)),
]
funnel_rows = []
for count, label, note in funnel_src:
    pct = round(100 * count / scaffolded, 1) if scaffolded else 0
    note_html = f' <span class="fn">{esc(note)}</span>' if note else ""
    if count:
        bar = f'<span class="ftrack" aria-hidden="true"><span class="fb" style="--w:{max(pct, 0.8)}%"></span></span>'
    else:
        bar = '<span class="ftrack" aria-hidden="true"></span>'
    funnel_rows.append(
        f'\n      <div class="frow">'
        f'<span class="fv">{n(count)}</span>'
        f'<span class="fl">{esc(label)}{note_html}</span>'
        f'{bar}</div>'
    )

# --- month ledger rows
rows = []
for m in months:
    label = month_label(m["month"])
    pct = round(100 * m["tool_calls"] / peak)
    rows.append(f"""
      <tr>
        <th scope="row">{esc(label)}</th>
        <td class="num">{n(m['sessions'])}</td>
        <td class="num">{n(m['messages'])}</td>
        <td class="num">{n(m['tool_calls'])}</td>
        <td class="num">{short(m['input_tokens'])}</td>
        <td class="num">{short(m['output_tokens'])}</td>
        <td class="bar-cell"><span class="bar" style="--w:{pct}%"></span></td>
      </tr>""")

totals_row = f"""
        <tr>
          <th scope="row">Total</th>
          <td class="num">{n(stats['agent_sessions'])}</td>
          <td class="num">{n(stats['agent_messages'])}</td>
          <td class="num">{n(stats['tool_calls'])}</td>
          <td class="num">{short(stats['input_tokens'])}</td>
          <td class="num">{short(stats['output_tokens'])}</td>
          <td class="bar-cell"></td>
        </tr>"""

# --- apps wall
app_months = []
for group in ARCHIVE["daily_apps"]:
    names = " ".join(f'<span class="app-name">{esc(a)}</span>' for a in group["apps"])
    app_months.append(f"""
      <div class="app-group">
        <p class="app-count"><strong>{len(group['apps'])}</strong> {esc(month_label(group['month']))}</p>
        <p class="app-list">{names}</p>
      </div>""")

# --- directory
def store_cell(a) -> str:
    label = esc(a["status_en"])
    if a.get("store_url"):
        return f'<a href="{esc(a["store_url"])}" rel="noopener">{label}</a>'
    return label


dir_rows = "".join(
    f"""
      <tr>
        <th scope="row">{esc(a['name'])}</th>
        <td class="tagline" lang="ja">{esc(a['tagline'])}</td>
        <td class="status{' is-live' if a.get('store_url') else (' is-review' if '審査' in a['status'] else '')}">{store_cell(a)}</td>
      </tr>""" for a in dir_apps)

store_rows = "".join(
    f"""
      <tr>
        <th scope="row"><a href="{esc(a['url'])}" rel="noopener">{esc(a['name'])}</a></th>
        <td class="num-ish">{esc(a['released'])}</td>
        <td class="num-ish">{esc(a['version'])}</td>
        <td class="num-ish">{'Free' if not a['price'] else esc(str(a['price']))}</td>
      </tr>""" for a in app_store)

sites = "".join(
    f"""
      <li>
        <a href="{esc(s['url'])}" rel="noopener">{esc(s['name'])}</a>
        <span>{esc(s['what'])}</span>
      </li>""" for s in ARCHIVE["sites"])

tools = "".join(
    f"""
      <li>
        <strong>{esc(t['name'])}</strong>
        <span>{esc(t['what'])}</span>
      </li>""" for t in ARCHIVE["tools"])

# narrative may reference live counts; fill them from the archive so prose and
# numbers can never drift apart
FILL = {"scaffolded": n(scaffolded), "live": str(live), "live_2026": str(len(live_2026)),
        "live_in_dir": str(len(live_in_dir)),
        "in_review": str(len(in_review)), "listed": str(len(dir_apps))}
headline = NARR["headline"].format_map(FILL)
dek = NARR["dek"].format_map(FILL)
intro_html = "".join("<p>" + esc(p.format_map(FILL)) + "</p>" for p in NARR["intro"] if p.strip())

cov = ARCHIVE.get("coverage", {})
cov_from = day_label(cov["first"]) if cov.get("first") else "August"
cov_to = day_label(cov["last"]) if cov.get("last") else "December"

month_notes = {m["month"]: m["line"] for m in NARR.get("months", [])}
month_notes_html = "".join(
    f'<p class="mn"><span class="mn-m">{esc(MONTH_NAMES[int(m["month"].split("-")[1]) - 1])}</span>'
    f'<span class="mn-t">{esc(month_notes[m["month"]])}</span></p>'
    for m in months if m["month"] in month_notes)

machine = [
    (n(stats["agent_sessions"]), "sessions"),
    (n(stats["agent_messages"]), "messages"),
    (n(stats["tool_calls"]), "tool calls"),
    (short(stats["input_tokens"]), "input tokens"),
    (short(stats["output_tokens"]), "output tokens"),
]
machine_html = "".join(
    f'<div class="mrow"><span class="mv">{esc(v)}</span><span class="ml">{esc(l)}</span></div>'
    for v, l in machine)

PAGE = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(headline)} — 2026 archive</title>
<meta name="description" content="{esc(dek)}">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Newsreader:ital,opsz,wght@0,6..72,300;0,6..72,400;0,6..72,600;1,6..72,300&family=IBM+Plex+Mono:wght@400;500&display=swap" rel="stylesheet">
<style>
  :root {{
    --paper: #F5EFE2;
    --paper-deep: #E2D6BC;
    --ink: #1B1815;
    --ink-soft: #4A423A;
    --mute: #6A6053;
    --rule: #D6CBB6;
    --accent: #B4361D;
    --ease: cubic-bezier(0.175, 0.885, 0.32, 1.275);
  }}

  *, *::before, *::after {{ box-sizing: border-box; }}
  html {{ -webkit-text-size-adjust: 100%; }}

  body {{
    margin: 0;
    background: var(--paper);
    color: var(--ink);
    font-family: "Newsreader", Georgia, serif;
    font-weight: 400;
    font-size: 18px;
    line-height: 1.6;
    -webkit-font-smoothing: antialiased;
  }}

  .wrap {{ max-width: 66rem; margin: 0 auto; padding: 0 1.5rem; }}

  a {{ color: var(--accent); text-underline-offset: 3px; }}
  a:hover {{ color: var(--ink); }}

  /* ---------- masthead ---------- */
  .masthead {{ padding: 2.5rem 0 0; }}
  .masthead .rule-top {{
    display: flex; justify-content: space-between; align-items: baseline;
    border-bottom: 2px solid var(--ink); padding-bottom: 0.45rem;
    font-family: "IBM Plex Mono", monospace; font-size: 0.72rem;
    letter-spacing: 0.06em; color: var(--ink-soft);
  }}
  h1 {{
    font-weight: 600;
    font-size: clamp(2.3rem, 6.4vw, 4.6rem);
    line-height: 1.02;
    letter-spacing: -0.03em;
    margin: 1.6rem 0 0;
    text-wrap: balance;
    max-width: 22ch;
  }}
  .dek {{
    font-size: clamp(1.15rem, 1.9vw, 1.4rem);
    font-weight: 300;
    line-height: 1.5;
    max-width: 38rem;
    margin: 1.1rem 0 0;
    color: var(--ink-soft);
  }}

  /* ---------- funnel ---------- */
  .funnel {{ margin: 2.75rem 0 0; border-top: 2px solid var(--ink); }}
  .frow {{
    display: grid;
    grid-template-columns: 6rem minmax(0, 1fr);
    align-items: baseline;
    padding: 0.85rem 0 0.95rem;
    border-bottom: 1px solid var(--rule);
  }}
  .fv {{
    font-family: "Newsreader", serif; font-weight: 600;
    font-size: clamp(2rem, 4vw, 2.7rem); line-height: 1;
    letter-spacing: -0.02em; font-variant-numeric: tabular-nums;
  }}
  .fl {{ font-size: 1.02rem; color: var(--ink-soft); }}
  .fn {{ font-family: "IBM Plex Mono", monospace; font-size: 0.78rem; color: var(--mute); }}
  .ftrack {{
    grid-column: 2; display: block; height: 0.45rem; margin-top: 0.6rem;
    background: var(--paper-deep); position: relative;
  }}
  .fb {{
    position: absolute; inset: 0 auto 0 0; width: var(--w); min-width: 3px;
    background: var(--accent); transform-origin: left;
    animation: grow 0.7s var(--ease) both;
  }}
  @keyframes grow {{ from {{ transform: scaleX(0); }} to {{ transform: scaleX(1); }} }}

  /* ---------- sections ---------- */
  section {{ padding: 3.25rem 0 0; }}
  h2 {{
    font-weight: 600; font-size: clamp(1.5rem, 2.6vw, 2rem);
    letter-spacing: -0.02em; line-height: 1.15; margin: 0 0 1.1rem;
  }}
  h3 {{
    font-weight: 600; font-size: 1.1rem; letter-spacing: -0.01em;
    margin: 1.8rem 0 0.4rem;
  }}
  .intro {{ padding-top: 2.5rem; }}
  .intro p {{ max-width: 34rem; margin: 0 0 1rem; font-weight: 300; font-size: clamp(1.05rem, 1.6vw, 1.2rem); }}
  .note {{ color: var(--mute); font-size: 0.95rem; margin: 1rem 0 0; max-width: 42rem; }}

  /* ---------- machine strip ---------- */
  .machine {{ display: grid; grid-template-columns: repeat(5, minmax(0, 1fr)); border-top: 1px solid var(--rule); border-bottom: 1px solid var(--rule); }}
  .mrow {{ padding: 1rem 0.8rem 1rem 0; border-right: 1px solid var(--rule); display: flex; flex-direction: column; gap: 0.1rem; }}
  .mrow:last-child {{ border-right: 0; }}
  .mrow:not(:first-child) {{ padding-left: 0.8rem; }}
  .mv {{ font-family: "IBM Plex Mono", monospace; font-size: 1.05rem; font-variant-numeric: tabular-nums; }}
  .ml {{ font-size: 0.88rem; color: var(--mute); }}
  .month-notes {{ margin: 1.6rem 0 0; max-width: 46rem; }}
  .mn {{
    display: grid; grid-template-columns: 5.5rem minmax(0, 1fr);
    gap: 0 1.2rem; align-items: baseline;
    margin: 0; padding: 0.55rem 0; border-bottom: 1px solid var(--rule);
  }}
  .mn-m {{
    font-family: "IBM Plex Mono", monospace; font-size: 0.72rem;
    letter-spacing: 0.04em; color: var(--mute);
  }}
  .mn-t {{ font-size: 1rem; color: var(--ink-soft); }}

  /* ---------- tables ---------- */
  .table-wrap {{ overflow-x: auto; position: relative; }}
  table {{ width: 100%; border-collapse: collapse; font-variant-numeric: tabular-nums; }}
  caption {{ text-align: left; color: var(--mute); font-size: 0.95rem; padding-bottom: 0.8rem; }}
  th, td {{ text-align: left; padding: 0.65rem 0.75rem 0.65rem 0; border-bottom: 1px solid var(--rule); vertical-align: baseline; }}
  thead th {{
    font-family: "IBM Plex Mono", monospace; font-weight: 500;
    font-size: 0.72rem; letter-spacing: 0.04em; color: var(--mute);
    border-bottom: 1px solid var(--ink);
  }}
  tbody th {{ font-weight: 600; white-space: nowrap; }}
  .num {{ font-family: "IBM Plex Mono", monospace; font-size: 0.88rem; white-space: nowrap; text-align: right; padding-right: 1.5rem; }}
  .sr-only {{ position: absolute; width: 1px; height: 1px; overflow: hidden; clip: rect(0 0 0 0); white-space: nowrap; }}
  tfoot th, tfoot td {{ border-bottom: 0; border-top: 2px solid var(--ink); }}
  .bar-cell {{ width: 20%; min-width: 84px; }}
  .bar {{
    display: block; height: 0.5rem; width: var(--w);
    background: var(--ink-soft); opacity: 0.55;
    transform-origin: left; animation: grow 0.7s var(--ease) both;
  }}
  .tagline {{ font-family: "Newsreader", serif; color: var(--ink-soft); }}
  .status.is-review {{ color: var(--accent); }}
  .status.is-live a {{ color: var(--ink); text-decoration: none; border-bottom: 1px solid var(--accent); }}
  .status.is-live a:hover {{ color: var(--accent); }}
  .num-ish {{ font-family: "IBM Plex Mono", monospace; font-size: 0.84rem; color: var(--ink-soft); white-space: nowrap; }}
  .status {{ font-family: "IBM Plex Mono", monospace; font-size: 0.76rem; color: var(--mute); white-space: nowrap; }}

  /* ---------- apps wall ---------- */
  .app-group {{ border-top: 1px solid var(--rule); padding: 1.2rem 0; }}
  .app-count {{ margin: 0 0 0.6rem; color: var(--mute); font-size: 0.92rem; }}
  .app-count strong {{ color: var(--ink); font-weight: 600; }}
  .app-list {{ margin: 0; line-height: 1.85; font-family: "IBM Plex Mono", monospace; font-size: 0.8rem; color: var(--ink-soft); }}
  .app-name {{ display: inline-block; margin-right: 0.5rem; }}
  .app-name::after {{ content: "·"; margin-left: 0.5rem; color: var(--rule); }}

  /* ---------- lists ---------- */
  .plain-list {{ list-style: none; margin: 0; padding: 0; }}
  .plain-list li {{
    padding: 0.9rem 0; border-bottom: 1px solid var(--rule);
    display: grid; grid-template-columns: minmax(9rem, 13rem) 1fr; gap: 1.25rem; align-items: baseline;
  }}
  .plain-list li:first-child {{ border-top: 1px solid var(--rule); }}
  .plain-list a, .plain-list strong {{ font-weight: 600; text-decoration: none; }}
  .plain-list a:hover {{ text-decoration: underline; }}
  .plain-list span {{ color: var(--ink-soft); font-size: 0.97rem; }}

  /* ---------- colophon ---------- */
  footer {{
    margin-top: 4.5rem; padding: 1.8rem 0 3.5rem; border-top: 2px solid var(--ink);
    display: grid; grid-template-columns: 1.5fr 1fr; gap: 2.5rem;
    font-size: 0.92rem; color: var(--ink-soft);
  }}
  footer p {{ margin: 0 0 0.9rem; }}
  footer code {{ font-family: "IBM Plex Mono", monospace; font-size: 0.8rem; color: var(--ink); }}
  footer h3 {{ margin-top: 0; font-size: 0.98rem; }}
  footer ul {{ list-style: none; padding: 0; margin: 0; }}
  footer li {{ margin-bottom: 0.35rem; }}

  @media (max-width: 720px) {{
    body {{ font-size: 17px; }}
    .machine {{ grid-template-columns: repeat(2, minmax(0, 1fr)); }}
    .mrow {{ border-right: 0; border-bottom: 1px solid var(--rule); padding-left: 0; }}
    .mrow:not(:first-child) {{ padding-left: 0; }}
    .plain-list li {{ grid-template-columns: 1fr; gap: 0.2rem; }}
    footer {{ grid-template-columns: 1fr; }}
    .frow {{ grid-template-columns: 4.5rem minmax(0, 1fr); }}
    .num {{ padding-right: 0.75rem; }}
  }}

  @media (prefers-reduced-motion: reduce) {{
    *, *::before, *::after {{ animation-duration: 0.01ms !important; transition-duration: 0.01ms !important; }}
  }}
</style>
</head>
<body>

<header class="masthead">
  <div class="wrap">
    <div class="rule-top">
      <span>2026 archive · session log {esc(cov_from)} – {esc(cov_to)}</span>
      <span>kichiemon.dev</span>
    </div>
    <h1>{esc(headline)}</h1>
    <p class="dek">{esc(dek)}</p>
    <div class="funnel">{''.join(funnel_rows)}
    </div>
  </div>
</header>

<main class="wrap">
  <section class="intro" aria-label="Introduction">
    {intro_html}
  </section>

  <section aria-labelledby="h-directory">
    <h2 id="h-directory">The {len(dir_apps)} on apps.kichiemon.dev</h2>
    <div class="table-wrap">
      <table>
        <caption>Directory entries with their App Store status on 2026-12-31. Taglines are the Japanese copy shipped with each app.</caption>
        <thead>
          <tr><th scope="col">App</th><th scope="col">Tagline</th><th scope="col">Status</th></tr>
        </thead>
        <tbody>{dir_rows}
        </tbody>
      </table>
    </div>
    <p class="note">{len(not_listed)} of the {len(dir_apps)} are not on the App Store yet, {len(in_review)} is with Apple ({esc(', '.join(a['name'] for a in in_review))}), and {len(live_in_dir)} are live.</p>
  </section>

  <section aria-labelledby="h-live">
    <h2 id="h-live">On the App Store now</h2>
    <div class="table-wrap">
      <table>
        <caption>Every app live under the developer account, read from the App Store lookup API on {esc(ARCHIVE['generated_at'][:10])}.</caption>
        <thead>
          <tr><th scope="col">App</th><th scope="col">Released</th><th scope="col">Version</th><th scope="col">Price</th></tr>
        </thead>
        <tbody>{store_rows}
        </tbody>
      </table>
    </div>
    <p class="note">{n(scaffolded - len(live_in_dir))} of the {n(scaffolded)} scaffolded apps are not on the App Store. The other {live - len(live_in_dir)} live apps on this account were released before the scaffolding loop, {live - 2} of them in 2026.</p>
  </section>

  <section aria-labelledby="h-machine">
    <h2 id="h-machine">The machine that made them</h2>
    <p class="note">Counted from the Hermes session database on one Mac, {esc(cov_from)} to {esc(cov_to)}. Activity, not output: it says how much was attempted.</p>
    <div class="machine">
      {machine_html}
    </div>
    <div class="table-wrap" style="margin-top:1.5rem">
      <table>
        <thead>
          <tr>
            <th scope="col">Month</th>
            <th scope="col">Sessions</th>
            <th scope="col">Messages</th>
            <th scope="col">Tool calls</th>
            <th scope="col">Input tokens</th>
            <th scope="col">Output tokens</th>
            <th scope="col"><span class="sr-only">Share of peak monthly tool calls</span></th>
          </tr>
        </thead>
        <tbody>{''.join(rows)}
        </tbody>
        <tfoot>{totals_row}
        </tfoot>
      </table>
    </div>
    <div class="month-notes">
      {month_notes_html}
    </div>
    <p class="note">Those lines are Gemini's, written from the table above and allowed no digits of its own.</p>
    <p class="note">Also on disk at year end: {n(stats['cron_jobs']['enabled'])} of {n(stats['cron_jobs']['total'])} cron jobs enabled, {n(stats['skills'])} skill files, {n(stats['repos'])} git repositories.</p>
  </section>

  <section aria-labelledby="h-apps">
    <h2 id="h-apps">The {n(scaffolded)} names</h2>
    <div class="app-months">
      {''.join(app_months)}
    </div>
  </section>

  <section aria-labelledby="h-sites">
    <h2 id="h-sites">Sites and tools still running</h2>
    <h3>Sites</h3>
    <ul class="plain-list">
      {sites}
    </ul>
    <h3>Tools</h3>
    <ul class="plain-list">
      {tools}
    </ul>
  </section>

  <footer>
    <div>
      <h3>How this page was made</h3>
      <p><code>scripts/collect.py</code> reads <code>~/.hermes/state.db</code>, the cron registry, <code>~/.hermes/skills</code>, the DailyApps folder and apps.kichiemon.dev, and writes <code>data/archive.json</code>. <code>scripts/build.py</code> renders this single static HTML file from it. <code>scripts/narrate.py</code> sends the collected JSON to Gemini with a response schema and gets back the headline, the deck and the five month lines; the draft is edited by hand, and the figures were never typed by hand.</p>
      <p>The counts cover {esc(cov_from)} to {esc(cov_to)} because the session database begins in August 2026, so this archive is the last five months of the year, not all twelve. The apps section is narrower still: the scaffolding loop ran from November.</p>
    </div>
    <div>
      <h3>Elsewhere</h3>
      <ul>
        <li><a href="https://github.com/kichiemon/year-2026" rel="noopener">github.com/kichiemon/year-2026</a></li>
        <li><a href="https://kichiemon.dev" rel="noopener">kichiemon.dev</a></li>
        <li><a href="https://apps.kichiemon.dev" rel="noopener">apps.kichiemon.dev</a></li>
      </ul>
    </div>
  </footer>
</main>

</body>
</html>
"""

os.makedirs(os.path.dirname(OUT), exist_ok=True)
with open(OUT, "w", encoding="utf-8") as f:
    f.write(PAGE)
print("wrote", OUT, f"({len(PAGE):,} chars) — funnel {scaffolded} / {len(dir_apps)} / {len(in_review)} / {live}")
