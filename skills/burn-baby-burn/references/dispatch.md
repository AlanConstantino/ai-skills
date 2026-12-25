# Directing work across harnesses

Use the host's current tool schemas and instructions. A requested provider, model, effort or independent reviewer is a constraint. Choose useful work first. Spare quota alone does not authorize spawning agents, changing defaults or enabling paid fallback.

## Choose the execution path

- When the user requests T3 Code and its tools are connected, use the T3 instructions below. For a different named host, use that host's supported operations.
- When the user leaves the host open, prefer the current harness. Check for native task creation, model selection, reasoning levels, status, and review support. Use only capabilities the host exposes. Verify each launch and report its actual status. If no separate jobs were requested, work directly in the current session.
- A delegated worker and a user-visible thread have different lifecycles. If the requested surface or model is unavailable, offer a complete brief for that surface and finish the authorized local portion. Do not substitute an internal worker for a requested thread, or label a self-check independent.

## T3 Code

| User intent | Action |
|---|---|
| “What should I run?” | Supply ranked, paste-ready briefs. |
| “Spin up a thread to do A, B and C” | One top-level `t3_thread_launch` containing all three deliverables. |
| “Kick off these three in their own threads” | One `create_threads` call with three individually scoped entries for a shared, read-only checkout. Use individual launches when they need different worktrees. |
| “Have another model verify the completed work” | Finish and preserve the first pass. Then use a fresh review delegate with the requested model. For a dedicated thread, include that explicit handoff in its brief so it owns reconciliation. |
| “Continue these” | Read and use the existing links. Check whether the work is still needed before sending anything. |

1. Use the available provider catalog (`orchestrator_capabilities`) as directed by the host. Resolve provider instance, exact model ID and effort option, including support for the requested value. Check enablement and delegation constraints. Respect local model-inheritance rules. If a choice is unsupported, report the specific gap and keep independent authorized work moving. Do not substitute a different model.
2. For example, when confirmed by the catalog, a batch entry or review delegate uses `target` with `{"providerInstanceId":"antigravity","model":"gemini-4-neon","options":{"thought_level":"xhigh"}}`. A single launch uses `modelSelection` with `{"instanceId":"codex","model":"gpt-6.3-astra","options":{"reasoningEffort":"xhigh"}}`. Use the same field mapping for either provider. Set the target on **each** job. Do not rely on parent defaults crossing providers.
3. Read-only investigations can share an active checkout. Give each its own question and output location. For edits, respect file ownership, isolate overlapping work, and preserve user changes. Check what a fresh worktree would omit. Do not let independent benchmark jobs compete for the same resource.
4. Use a distinct `clientRequestId` for each launch or batch. Reuse that ID on a retry after checking whether the request already landed. Check each returned link and run with `t3_thread_read`. Read `t3_thread_configure` without a model selection to verify the configured effort. Distinguish configured from actually executed, queued from running, and running from complete. Report failed or missing launches individually. Return the exact links the host provides.
5. For launch-only requests, return after verifying startup. When results are requested, follow the host's wait and completion instructions. Keep the original run and any follow-up completion in scope. If T3 is unavailable, say so, supply ready-to-run briefs, and continue permitted work locally. Never claim the jobs ran.

## Write a self-contained brief

Include the project and starting state, desired outcome, relevant artifacts, evidence rules, exclusions, a deadline if known and exactly where results belong. Child contexts may not inherit this conversation. Each investigation should finish on its own even if another fails. For example, adapt the following to the actual project.

> Investigate the slowest stage of [workflow] in [project]. Use [existing data] to establish a baseline. Separate startup from steady state. Leave [adjacent subsystem] to its own audit. Rank changes by impact, confidence and risk. Show source locations, measured evidence, what would disprove the hypothesis and a reproducible benchmark. Preserve [quality constraint]. This pass is read-only. Post the report in this thread. Stop opening new work by [time and zone] and deliver partial results by [deadline]. Stop sooner if more work would repeat findings.

An end-to-end performance thread should own **where time goes**, a quality thread should own **what can break**, and a specialist thread should own **how one subsystem could improve**. Do not send three copies of the same broad request. When implementation is authorized, define the smallest verifiable changes, a rollback point and what would invalidate a claimed improvement.

## Independent review

- Preserve the draft, evidence, original question and exact revision or observation window. Give the reviewer access to the relevant artifacts in its environment. Share no credentials, unrelated records or raw private history. Keep review local to authorized sources.
- Ask for an independent calculation or reproduction first, followed by comparison against the completed work. Request counterexamples, missing denominators, measurement errors, simpler options and a verdict of supported, disputed or unverified for material claims.
- Use a separate context for the reviewer. When T3 delegation is requested, use `delegate_task` with `role: "review"` and the verified target. Give the reviewer no mandate to edit the draft. Do not start a simultaneous “review” of unfinished work.
- Recheck disagreements against primary evidence, correct the report, retain unresolved disagreements and disclose gaps. Check the recorded execution model when available. Default to one review and reconciliation. Repeat only for material unresolved questions within the remaining budget and any user cap. A failed or skipped review must remain visible.
