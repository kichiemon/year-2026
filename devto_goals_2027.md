---
title: "2027: fewer apps, more of them actually listed"
published: true
tags: devchallenge, newyearchallenge, career
---

*This is a submission for the [DEV New Year Challenge: Write About Your Goals for 2027](https://dev.to/challenges/new-year-2026-12-30)*

## What 2026 actually produced

I scaffolded 147 iOS apps in two months. Fourteen of them made it to my app directory. Eleven are still not on the store, one is with Apple in review, and two are actually live.

The full ledger is at [year-2026.pages.dev](https://year-2026.pages.dev) if you want to see where the queue went.

That is the whole lesson of 2026 in three sentences. The factory worked — I could generate, build, screenshot and submit an app without touching Xcode by hand — but output speed was never the bottleneck. The bottleneck is everything that happens after the last `git commit`: store listings, screenshots that pass review, privacy pages, a reason for a stranger to install it, and the patience to run the loop long enough for one app to get downloads.

I also ran an agent fleet all year (5,612 sessions, 219,263 tool calls, 106 live cron jobs), and it produced the same asymmetry in a different form: a lot of motion, a modest number of things that a person outside my machine actually used.

So my 2027 goals are mostly about narrowing.

## 1. Ship 12 apps that are genuinely listed, not 147 scaffolds

One app a month, finished. "Finished" means: listed on the App Store, screenshots through review, store listing copy written for a person searching for the problem, and at least one release after launch.

I already have the pipeline. What I do not have is a definition of done that a scaffold cannot satisfy. In 2027 an app does not count if it is only in the repository.

## 2. Kill half the cron jobs, and let the survivors prove themselves

150 cron jobs, 106 enabled, 44 disabled. Some of those jobs exist because a good idea appeared at 2am and was easier to schedule than to evaluate. Every one of them costs attention when it fails silently.

The rule for 2027: a job that has not produced a measurable result in a month gets deleted, not paused. I want a smaller fleet I actually read the output of, and I want the number of jobs to fall until each one has a consumer.

## 3. Measure one thing per project, and let it be an outside signal

In 2026 my numbers were mostly about my own activity: sessions, tokens, tool calls. Those are easy to collect and easy to fool myself with. They do not correlate with anything a user feels.

For 2027 each project gets exactly one outside number:

- The apps: installs and App Store impressions.
- The sites: clicks from search and affiliate revenue, not pageviews.
- The tools: people who run the tool without me telling them to.

One number, checked weekly, written down. If a project has no outside number, that is a signal about the project, not about the measurement.

## 4. Write less code that only I can run

I have 86 local repositories and a fleet of custom scripts. That is a private workshop, and private workshops are hard to hand over, hard to return to after a month away, and impossible for anyone else to help with.

I want at least three of those tools to work for someone who is not me: a README a stranger can follow, a clean install, an issue tracker that does not depend on me remembering the context. `simshot` and my App Store Connect CLI are the first candidates, because they solve a problem every iOS developer has and they already run outside my machine.

## 5. Keep the writing habit, but write about things that failed

My technical posts in 2026 were all "here is a thing I built". The more useful posts were the ones where something broke: a contrast ratio that failed AA, a SQL timestamp column that returned zero rows, an animation that hid the content it was supposed to reveal.

In 2027 I want to write about what did not work — including the 145 scaffolded apps that never shipped — at least once for every post about something that did. That is the part of a build log that other people can actually use.

## What I am not changing

The habit of building something every day. The daily rotation of small improvements to the things already running. The willingness to automate a boring step even when doing it by hand would have been faster this once.

2026 was the year I built the factory. 2027 is the year I decide what to put through it.
