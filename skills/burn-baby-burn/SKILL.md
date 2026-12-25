---
name: burn-baby-burn
description: Plan useful agent work before a usage reset, audit workflow failures and reasoning costs, or dispatch requested jobs for independent review. Use for "burn baby burn", "use up my tokens", "maximize my usage", a Limits screenshot, or finding custom skill opportunities in agent history.
---

# Burn Baby Burn

Maximize useful results the user can act on before the next constraint. A well-supported decision to leave a change alone counts. Finish when useful work runs out.

## Adapt to this harness

Use the current host's tools and account. Planning and auditing work without T3 Code or Codex. Resolve scripts and references relative to this skill's directory, including through symlinks. Keep the user's project as the working directory. When files or shell tools are unavailable, work from supplied data and give ready-to-run briefs. Never assume that access to a model means access to its usage meter or that one host can create threads in another.

## Pick up at the requested step

- **Bare invocation or advice** — assess available usage, inspect the current project lightly, and give a ranked plan with a ready-to-send first assignment. No jobs start from a plan. Carry forward selections, screenshots and constraints across turns.
- **Audit my usage or workflow** — use [the history audit](references/history.md). A standalone audit needs no quota screenshot. A request to suggest skills ends at recommendations.
- **Launch or run** — execute the chosen scope with [the dispatch guide](references/dispatch.md). Preserve the requested host, number of threads, models, effort, project, and review order. Explicit “launch these three” is sufficient direction. A request to kick off work ends with verified links or host job identifiers, unless the user also wants results here.
- **Review or continue** — retrieve existing work, check what changed, then verify or implement only what the user requested. Avoid duplicating active investigations.

## Read the limits when planning around a reset

Prefer a fresh provider reading, the user's Limits screenshot, or their figures. If a video or article inspired the request, extract the applicable ideas with source locations and separate them from your recommendations. Verify current limits against the user's actual data. A provider promotion in a video is weak evidence for anyone else's plan.

1. Record the observation time, timezone, account or provider, model pool, session and weekly windows, percent **left**, and next event for each. Convert used to remaining once. A “+9% in 3h” label indicates replenishment. Preserve it as shown unless a full reset is confirmed. Keep missing timers unknown.
2. Use the relevant account's read-only usage display. Where available, Antigravity offers `agy usage --json`, Jcode offers `jcode usage --json`, and `python3 scripts/windows.py --codex` reads a recent local Codex sample. Inspect only the requested provider's limits and omit account details. Both Python helpers require Python 3.9+. Check the timestamp and profile. A passed reset invalidates the old reading. If essential figures are missing, ask once for a Limits screenshot or remaining percentage and time, and keep working on useful candidates.
3. Supply one `--window` per bucket. Give a duration alone only for a known reset. Without `--captured-at` the helper assumes now. For older screenshots use an ISO timestamp with offset, especially across midnight. Avoid inferring AM/PM or a hard cutoff from an ambiguous clock.

```sh
python3 scripts/windows.py --window "A session" 91 "+9% in 3h 49m" \
  --window "A weekly" 88 "1d 18h" --window "B weekly" 44 1d16h \
  --window "A other models" 100 '?'
```

4. A job must fit **all** windows that apply. Subtract the user's reserve from each applicable window separately. Use `--hold-points 5` when asked to keep five percentage points in every window. If any has no headroom, skip that pool. A session refresh can leave a depleted weekly allowance in place. Never add percentages, compare them as equal units across plans, or convert them to tokens or dollars without evidence. Avoid paid overages, extra accounts, new subscriptions or external compute without authorization.
5. Prioritize usable capacity expiring soon. Budget time for review and handoff. The helper suggests stopping new work 10 minutes before a known reset, adjustable with `--reserve-minutes`. A written deadline is best effort. If a strict cutoff matters, verify an enforceable limit or keep work supervised and short. Pass any applicable cutoff to every worker, check the clock and fresh usage before each new batch, and stop at the earliest relevant boundary.

## Build a worklist worth running

Check the active goal, applicable project instructions, current branch, dirty changes, nearby logs, recent commits, prior findings and existing tasks as relevant. Use evidence from this project. For a general request, favor improvements that keep paying off across sessions.

| Candidate | Concrete outcome |
|---|---|
| Performance and iteration speed | Establish a baseline, identify the limiting stage and propose a controlled A/B experiment with an ambitious measurable target and quality guardrails. |
| Correctness and technical debt | Trace reachable failures, duplication and outdated workarounds. Rank fixes by user impact, evidence and regression risk. |
| Deep subsystem investigation | Trace an expensive path end to end, identify the mechanism, and name the counters or observations that would confirm it. |
| Workflow and reasoning audit | Find repeated failures, work worth packaging, and candidates for cheaper reasoning. Validate against independent examples. |
| Backlog and verification | Recheck stale issues against current code, reproduce a recurring defect, or shorten a slow check. Keep closures, deletions and publication separate from triage. |

Rank by likely benefit, confidence, repeat value, fit before reset, machine load, overlap and effort to review. With minutes left, verify one finding or package an existing result. With hours available, stage discovery, then authorized changes, then verification. If consumption is unknown, start with one representative task and recheck headroom before scaling. Respect explicit batch requests. Parallelize separate questions when requested and serialize jobs that contend for one device, GPU, cache or benchmark environment.

## Deliver

Lead with **what to run now and why**. Show the relevant limits and the cutoff with its source. For each recommended job give the provider or pool, scope, expected deliverable, proof of success and a stop condition. Mark duration estimates and unverified assumptions. Give one next action or the live thread links. For completed work report confirmed wins, disagreements, remaining uncertainty and the best next experiment. Avoid busy loops, synthetic token burning and claims that token volume measures value.
