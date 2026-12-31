#!/usr/bin/env python3
"""Render site/index.html from data/archive.json + data/narrative.json.

Static output, no build step, no dependencies. Run after collect.py/narrate.py.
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


def esc(s) -> str:
    return html.escape(str(s))


stats = ARCHIVE["stats"]
months = ARCHIVE["months"]
peak = max(m["tool_calls"] for m in months) or 1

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
dir_rows = "".join(
    f"""
      <tr>
        <th scope="row">{esc(a['name'])}</th>
        <td>{esc(a['tagline'])}</td>
        <td class="status">{esc(a['status'].replace('現在ストア', '').replace('App Store ', 'App Store '))}</td>
      </tr>""" for a in ARCHIVE["app_directory"])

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

themes = "".join(
    f"""
      <article class="theme">
        <h3>{esc(t['title'])}</h3>
        <p>{esc(t['body'])}</p>
      </article>""" for t in NARR["themes"])

month_notes = "".join(
    f"""
      <li>
        <span class="note-month">{esc(month_label(k))}</span>
        <span class="note-text">{esc(v)}</span>
      </li>""" for k, v in NARR["months"].items())

ledger = [
    (n(stats["agent_sessions"]), "agent sessions"),
    (n(stats["agent_messages"]), "messages"),
    (n(stats["tool_calls"]), "tool calls"),
    (short(stats["input_tokens"]), "input tokens"),
    (short(stats["output_tokens"]), "output tokens"),
    (n(stats["apps_scaffolded"]), "iOS apps scaffolded"),
    (n(len(ARCHIVE["app_directory"])), "apps on the directory"),
    (f"{stats['cron_jobs']['enabled']}/{stats['cron_jobs']['total']}", "cron jobs live"),
    (n(stats["skills"]), "skills"),
    (n(stats["repos"]), "repositories"),
]
ledger_html = "".join(
    f'<div class="ledger-item"><span class="ledger-value">{esc(v)}</span><span class="ledger-label">{esc(l)}</span></div>'
    for v, l in ledger)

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

intro_html = ''.join('<p>' + esc(p) + '</p>' for p in NARR['intro'].split('\n\n') if p.strip())

PAGE = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(NARR['headline'])} — 2026 archive</title>
<meta name="description" content="A personal 2026 archive: 5,597 agent sessions, 146 scaffolded iOS apps, five live sites, and the numbers behind all of it.">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Newsreader:ital,opsz,wght@0,6..72,300;0,6..72,600;1,6..72,300&family=IBM+Plex+Mono:wght@400;500&family=IBM+Plex+Sans:wght@400;500;600&display=swap" rel="stylesheet">
<style>
  :root {{
    --paper: #F5EFE2;
    --paper-deep: #EFE7D6;
    --ink: #1B1815;
    --ink-soft: #4A423A;
    --mute: #6A6053;
    --rule: #D6CBB6;
    --accent: #B4361D;
    --accent-bright: #D8482A;
    --ease: cubic-bezier(0.175, 0.885, 0.32, 1.275);
  }}

  *, *::before, *::after {{ box-sizing: border-box; }}

  html {{ -webkit-text-size-adjust: 100%; }}

  body {{
    margin: 0;
    background:
      radial-gradient(ellipse 90% 60% at 15% -10%, rgba(180, 54, 29, 0.06), transparent 60%),
      radial-gradient(ellipse 70% 50% at 95% 10%, rgba(90, 70, 40, 0.05), transparent 60%),
      var(--paper);
    color: var(--ink);
    font-family: "IBM Plex Sans", -apple-system, BlinkMacSystemFont, sans-serif;
    font-size: 17px;
    line-height: 1.65;
    -webkit-font-smoothing: antialiased;
  }}

  .wrap {{ max-width: 68rem; margin: 0 auto; padding: 0 1.5rem; }}

  a {{ color: var(--accent); text-underline-offset: 3px; }}
  a:hover {{ color: var(--accent-bright); }}

  /* ---------- masthead ---------- */
  .masthead {{ padding: 3.5rem 0 1.5rem; }}
  .masthead .rule-top {{
    display: flex; justify-content: space-between; align-items: baseline;
    border-bottom: 2px solid var(--ink); padding-bottom: 0.5rem;
    font-family: "IBM Plex Mono", monospace; font-size: 0.75rem;
    letter-spacing: 0.08em; text-transform: uppercase; color: var(--ink-soft);
  }}
  h1 {{
    font-family: "Newsreader", Georgia, serif;
    font-weight: 600;
    font-size: clamp(2.6rem, 8vw, 5.6rem);
    line-height: 0.98;
    letter-spacing: -0.035em;
    margin: 1.5rem 0 0;
    text-wrap: balance;
  }}
  h1 em {{ font-style: italic; font-weight: 300; color: var(--accent); }}

  /* ---------- ledger strip ---------- */
  .ledger {{
    display: grid;
    grid-template-columns: repeat(5, minmax(0, 1fr));
    gap: 0;
    border-top: 1px solid var(--rule);
    border-bottom: 1px solid var(--rule);
    margin: 2.5rem 0 0;
  }}
  .ledger-item {{
    padding: 1.1rem 0.9rem;
    border-right: 1px solid var(--rule);
    display: flex; flex-direction: column; gap: 0.25rem;
  }}
  .ledger-item:nth-child(5n) {{ border-right: 0; }}
  .ledger-item:nth-child(-n+5) {{ border-bottom: 1px solid var(--rule); }}
  .ledger-value {{
    font-family: "Newsreader", serif; font-weight: 600;
    font-size: clamp(1.6rem, 3vw, 2.2rem); line-height: 1; letter-spacing: -0.02em;
    font-variant-numeric: tabular-nums;
  }}
  .ledger-label {{
    font-family: "IBM Plex Mono", monospace; font-size: 0.68rem;
    letter-spacing: 0.05em; text-transform: uppercase; color: var(--mute);
  }}

  /* ---------- sections ---------- */
  section {{ padding: 3.5rem 0 0; }}
  .intro {{ padding-top: 2.25rem; }}
  h2 {{
    font-family: "Newsreader", serif; font-weight: 600;
    font-size: clamp(1.7rem, 3.4vw, 2.5rem); letter-spacing: -0.025em;
    margin: 0 0 1.5rem; line-height: 1.1;
  }}
  .intro p {{
    font-family: "Newsreader", serif; font-weight: 300;
    font-size: clamp(1.15rem, 2vw, 1.45rem); line-height: 1.55;
    max-width: 44rem; color: var(--ink);
  }}
  .intro p:first-of-type::first-letter {{
    float: left; font-size: 3.6rem; line-height: 0.8; padding: 0.12em 0.12em 0 0;
    font-weight: 600; color: var(--accent);
  }}

  /* ---------- table ---------- */
  .table-wrap {{ overflow-x: auto; }}
  table {{
    width: 100%; border-collapse: collapse;
    font-variant-numeric: tabular-nums;
  }}
  caption {{ text-align: left; color: var(--mute); font-size: 0.85rem; padding-bottom: 0.75rem; }}
  th, td {{ text-align: left; padding: 0.75rem 0.75rem 0.75rem 0; border-bottom: 1px solid var(--rule); }}
  thead th {{
    font-family: "IBM Plex Mono", monospace; font-weight: 500;
    font-size: 0.7rem; letter-spacing: 0.06em; text-transform: uppercase; color: var(--mute);
    border-bottom: 1px solid var(--ink);
  }}
  tbody th {{ font-weight: 500; white-space: nowrap; }}
  .num {{ font-family: "IBM Plex Mono", monospace; font-size: 0.9rem; white-space: nowrap; text-align: right; padding-right: 1.5rem; }}
  .sr-only {{ position: absolute; width: 1px; height: 1px; overflow: hidden; clip: rect(0 0 0 0); white-space: nowrap; }}
  tfoot th, tfoot td {{ border-bottom: 0; border-top: 2px solid var(--ink); font-weight: 600; }}
  .bar-cell {{ width: 22%; min-width: 90px; }}
  .bar {{
    display: block; height: 0.55rem; width: var(--w);
    background: linear-gradient(90deg, var(--accent-bright), var(--accent));
    transform-origin: left; animation: grow 0.9s var(--ease) both;
  }}
  @keyframes grow {{ from {{ transform: scaleX(0); }} to {{ transform: scaleX(1); }} }}

  /* ---------- month notes ---------- */
  .notes {{ list-style: none; padding: 0; margin: 2.5rem 0 0; display: grid; gap: 1.2rem; }}
  .notes li {{ display: grid; grid-template-columns: 11rem 1fr; gap: 1rem; align-items: baseline; }}
  .note-month {{
    font-family: "IBM Plex Mono", monospace; font-size: 0.78rem;
    letter-spacing: 0.04em; text-transform: uppercase; color: var(--accent);
  }}
  .note-text {{ font-family: "Newsreader", serif; font-weight: 300; font-size: 1.08rem; }}

  /* ---------- apps wall ---------- */
  .app-group {{ border-top: 1px solid var(--rule); padding: 1.4rem 0; }}
  .app-count {{
    font-family: "IBM Plex Mono", monospace; font-size: 0.72rem;
    letter-spacing: 0.05em; text-transform: uppercase; color: var(--mute);
    margin: 0 0 0.7rem;
  }}
  .app-count strong {{ color: var(--accent); font-weight: 600; }}
  .app-list {{ margin: 0; line-height: 1.9; }}
  .app-name {{
    font-family: "IBM Plex Mono", monospace; font-size: 0.82rem;
    display: inline-block; margin-right: 0.55rem; color: var(--ink-soft);
  }}
  .app-name::after {{ content: "·"; margin-left: 0.55rem; color: var(--rule); }}

  /* ---------- directory ---------- */
  .status {{ font-family: "IBM Plex Mono", monospace; font-size: 0.72rem; color: var(--mute); white-space: nowrap; }}

  /* ---------- lists ---------- */
  .plain-list {{ list-style: none; margin: 0; padding: 0; }}
  .plain-list li {{
    padding: 1rem 0; border-bottom: 1px solid var(--rule);
    display: grid; grid-template-columns: minmax(9rem, 13rem) 1fr; gap: 1.25rem;
    align-items: baseline;
  }}
  .plain-list li:first-child {{ border-top: 1px solid var(--rule); }}
  .group-head {{
    font-family: "IBM Plex Mono", monospace; font-weight: 500; font-size: 0.72rem;
    letter-spacing: 0.08em; text-transform: uppercase; color: var(--mute);
    margin: 2rem 0 0.6rem;
  }}
  .plain-list a, .plain-list strong {{ font-weight: 600; text-decoration: none; }}
  .plain-list a:hover {{ text-decoration: underline; }}
  .plain-list span {{ color: var(--ink-soft); font-size: 0.96rem; }}

  /* ---------- themes ---------- */
  .themes {{ display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 2.5rem 3.5rem; margin-top: 0.5rem; }}
  .theme {{ border-top: 2px solid var(--ink); padding-top: 0.9rem; }}
  .theme h3 {{
    font-family: "Newsreader", serif; font-weight: 600;
    font-size: 1.35rem; letter-spacing: -0.015em; margin: 0 0 0.6rem;
  }}
  .theme p {{ margin: 0; color: var(--ink-soft); font-size: 0.97rem; }}

  /* ---------- colophon ---------- */
  footer {{
    margin-top: 5rem; padding: 2rem 0 3.5rem; border-top: 2px solid var(--ink);
    display: grid; grid-template-columns: 1.4fr 1fr; gap: 2rem;
    font-size: 0.9rem; color: var(--ink-soft);
  }}
  footer h3 {{
    font-family: "IBM Plex Mono", monospace; font-size: 0.7rem; font-weight: 500;
    letter-spacing: 0.08em; text-transform: uppercase; color: var(--mute);
    margin: 0 0 0.5rem;
  }}
  footer p {{ margin: 0 0 1rem; }}
  footer code {{ font-family: "IBM Plex Mono", monospace; font-size: 0.82rem; color: var(--ink); }}

  .reveal {{ opacity: 0; transform: translateY(14px); transition: opacity 0.5s var(--ease), transform 0.5s var(--ease); }}
  .reveal.in {{ opacity: 1; transform: none; }}

  @media (max-width: 720px) {{
    body {{ font-size: 16px; }}
    .notes li {{ grid-template-columns: 1fr; gap: 0.15rem; }}
    .plain-list li {{ grid-template-columns: 1fr; gap: 0.25rem; }}
    footer {{ grid-template-columns: 1fr; }}
    .themes {{ grid-template-columns: 1fr; }}
    .ledger {{ grid-template-columns: repeat(2, minmax(0, 1fr)); }}
    .ledger-item {{ padding: 0.9rem 0.7rem; border-right: 0; border-bottom: 1px solid var(--rule); }}
    .ledger-item:nth-child(5n) {{ border-right: 0; }}
    .num {{ padding-right: 0.75rem; }}
  }}

  @media (prefers-reduced-motion: reduce) {{
    *, *::before, *::after {{ animation-duration: 0.01ms !important; transition-duration: 0.01ms !important; }}
    .reveal {{ opacity: 1; transform: none; }}
  }}
</style>
</head>
<body>

<header class="masthead">
  <div class="wrap">
    <div class="rule-top">
      <span>2026 in review</span>
      <span>kichiemon.dev</span>
    </div>
    <h1>{esc(NARR['headline']).replace(': ', ': <em>').replace('building the factory, logging the output', 'building the factory, logging the output</em>')}</h1>
    <div class="ledger">
      {ledger_html}
    </div>
  </div>
</header>

<main class="wrap">
  <section class="intro" aria-label="Introduction">
{intro_html}
  </section>

  <section aria-labelledby="h-agents">
    <h2 id="h-agents">What the agent fleet did</h2>
    <div class="table-wrap">
      <table>
        <caption>Every session logged by the Hermes agent on this machine, by month.</caption>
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
    <ul class="notes">
      {month_notes}
    </ul>
  </section>

  <section aria-labelledby="h-apps">
    <h2 id="h-apps">146 apps, two months</h2>
    <div class="app-months">
      {''.join(app_months)}
    </div>
  </section>

  <section aria-labelledby="h-directory">
    <h2 id="h-directory">What is actually on the story shelf</h2>
    <div class="table-wrap">
      <table>
        <thead>
          <tr><th scope="col">App</th><th scope="col">What it does</th><th scope="col">Store status</th></tr>
        </thead>
        <tbody>{dir_rows}
        </tbody>
      </table>
    </div>
  </section>

  <section aria-labelledby="h-sites">
    <h2 id="h-sites">Sites and tools kept running</h2>
    <h3 class="group-head">Sites</h3>
    <ul class="plain-list">
      {sites}
    </ul>
    <h3 class="group-head">Tools</h3>
    <ul class="plain-list">
      {tools}
    </ul>
  </section>

  <section aria-labelledby="h-themes">
    <h2 id="h-themes">Four things the year was really about</h2>
    <div class="themes">
      {themes}
    </div>
  </section>

  <footer>
    <div>
      <h3>How this archive works</h3>
      <p><code>scripts/collect.py</code> reads the local Hermes session database, the cron registry, the skills directory and the app directory, and writes <code>data/archive.json</code>. <code>scripts/narrate.py</code> sends that JSON to Gemini, which writes the month notes, themes and intro. <code>scripts/build.py</code> renders this page as static HTML.</p>
      <p>Nothing here is hand-edited prose about numbers. If a number is wrong, the collector is wrong.</p>
    </div>
    <div>
      <h3>Elsewhere</h3>
      <p><a href="https://github.com/kichiemon/year-2026">github.com/kichiemon/year-2026</a><br>
      <a href="https://kichiemon.dev">kichiemon.dev</a><br>
      <a href="https://apps.kichiemon.dev">apps.kichiemon.dev</a></p>
      <p>Built December 2026.</p>
    </div>
  </footer>
</main>

<script>
  const io = new IntersectionObserver((entries) => {{
    for (const e of entries) {{
      if (e.isIntersecting) {{ e.target.classList.add('in'); io.unobserve(e.target); }}
    }}
  }}, {{ threshold: 0.08 }});
  document.querySelectorAll('section, .theme, .app-group').forEach((el) => {{
    el.classList.add('reveal');
    io.observe(el);
  }});
</script>
</body>
</html>
"""

os.makedirs(os.path.dirname(OUT), exist_ok=True)
with open(OUT, "w") as f:
    f.write(PAGE)
print("wrote", OUT, f"({len(PAGE):,} bytes)")
