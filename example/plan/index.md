---
title: Example plan
summary: A plan for a set of runs, with the question, the runs, what is done and what is next.
subtitle: A plan written as a page, with its own password
authors: [A. Author]
tags: [example, plan]
commits: https://github.com/ITA-Solar/Dispatch-Bifrost/commit/
---

A plan is a page like any other: one folder in `content/`, listed in `content/site.yml`.
Keep the plan and the results apart, or in one project, as suits the readers: each
project has its own password.

## Question

One paragraph: what the runs should decide, and why it matters.

## Runs

| run | from | what differs | machine | status |
|---|---|---|---|---|
| example.base | — | relaxed convection, 48 km | 8 nodes | done |
| example.run | example.base @ 40 | a 24 km band, −1 … 4 Mm | 8 nodes | running |
| example.next | example.run @ 60 | a 12 km band | 32 nodes | planned |

## Done

- **2026-12-01**: `example.run` started on `develop` @ `c95c7b3340`.
- **2026-12-06**: the 24 km band resolves the shocks; the next run keeps it.

## Next

1. Start `example.next` from snapshot 60.
2. Compare the three resolutions at t = 20 (figures on the report page).

## Open questions

- Is 12 km enough, or does the answer change again at 6 km?
