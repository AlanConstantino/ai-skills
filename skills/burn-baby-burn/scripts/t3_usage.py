"""Read a local T3 v2 database and summarize run metadata without returning message text."""
import argparse
import json
import sqlite3
import statistics
from collections import Counter, defaultdict
from contextlib import closing
from datetime import datetime, timedelta, timezone
from pathlib import Path


# Group attempts before joining. Skip ambiguous meters rather than choosing one by row order.
QUERY = """
WITH selected AS (
  SELECT r.run_id, r.thread_id, t.project_id, r.provider,
    CASE WHEN r.completed_at < :end THEN r.status ELSE 'open' END AS state,
    CASE WHEN json_extract(t.payload_json,'$.lineage.relationshipToParent')='subagent' THEN 'child'
         WHEN json_extract(m.payload_json,'$.createdBy')='user' THEN 'user'
         WHEN json_extract(m.payload_json,'$.createdBy') IS NULL THEN 'unknown'
         ELSE 'auto' END AS origin,
    json_extract(r.payload_json,'$.modelSelection.model') AS model,
    json_extract(r.payload_json,'$.modelSelection.options') AS options
  FROM orchestration_v2_projection_runs r
  LEFT JOIN orchestration_v2_projection_threads t USING(thread_id)
  LEFT JOIN orchestration_v2_projection_messages m
    ON m.message_id=json_extract(r.payload_json,'$.userMessageId')
  WHERE r.requested_at >= :start AND r.requested_at < :end
    AND (:project IS NULL OR t.project_id=:project)
), turns AS (
  SELECT a.run_id, count(*) AS attempts,
    CASE WHEN count(*)=1
         AND json_extract(p.payload_json,'$.turnTokenUsage.usageStatus')='complete'
         AND json_extract(p.payload_json,'$.turnTokenUsage.usageScope')='main_agent'
         THEN json_extract(p.payload_json,'$.turnTokenUsage.reasoningTokens') END AS tokens
  FROM orchestration_v2_projection_provider_turns p
  JOIN orchestration_v2_projection_run_attempts a ON a.attempt_id=p.run_attempt_id
  WHERE p.started_at >= :start AND p.started_at < :end
  GROUP BY a.run_id
), problems AS (
  SELECT run_id,
    sum(type='error') AS errors,
    sum(type='compaction' AND status='failed') AS failed_compactions
  FROM orchestration_v2_projection_turn_items
  WHERE updated_at >= :start AND updated_at < :end AND type IN ('error','compaction')
  GROUP BY run_id
)
SELECT selected.*, turns.tokens, turns.attempts, problems.errors, problems.failed_compactions
FROM selected LEFT JOIN turns USING(run_id) LEFT JOIN problems USING(run_id)
"""


def timestamp(dt):
    return dt.astimezone(timezone.utc).isoformat(timespec="milliseconds").replace("+00:00", "Z")


def summary(runs):
    done = [r for r in runs if r["state"] == "completed"]
    values = [r["tokens"] for r in done if type(r["tokens"]) is int and r["tokens"] >= 0]
    return dict(starts=len(runs), threads=len({r["thread_id"] for r in runs}),
                states=dict(Counter(r["state"] for r in runs)),
                error_events=sum(r["errors"] or 0 for r in runs),
                failed_compactions=sum(r["failed_compactions"] or 0 for r in runs),
                ambiguous_completed=sum((r["attempts"] or 0) > 1 for r in done),
                metered=len(values), unmetered=len(done) - len(values),
                reasoning_tokens=sum(values) if values else None,
                median_reasoning=statistics.median(values) if values else None)


def aggregate(rows, excluded):
    by_origin = defaultdict(list)
    by_setting = defaultdict(list)
    seen = set()
    included = []
    for r in rows:
        if r["run_id"] in seen:
            raise ValueError("Ambiguous run join. Check the local T3 schema.")
        seen.add(r["run_id"])
        if r["run_id"] in excluded:
            continue
        options = json.loads(r["options"] or "[]")
        if isinstance(options, list):
            options = {opt["id"]: opt.get("value") for opt in options}
        effort = next((options[k] for k in ("reasoningEffort", "thought_level", "effort", "thinking")
                       if k in options), None)
        included.append(r)
        by_origin[r["origin"]].append(r)
        by_setting[r["origin"], r["provider"], r["model"], effort].append(r)
    return dict(excluded=len(excluded & seen), projects=len({r["project_id"] for r in included} - {None}),
                overall=summary(included),
                origins={k: summary(v) for k, v in sorted(by_origin.items())},
                settings=[dict(origin=k[0], provider=k[1], model=k[2], requested_effort=k[3], **summary(v))
                          for k, v in sorted(by_setting.items(), key=lambda item: -len(item[1]))])


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--db", type=Path, default=Path.home() / ".t3/userdata/statev2.sqlite")
    cli.add_argument("--days", type=int, default=30)
    cli.add_argument("--until", help="Exclusive ISO cutoff with time zone, defaults to now")
    cli.add_argument("--project", help="Optional T3 project ID")
    cli.add_argument("--exclude-run", action="append", default=[], help="Repeat for in-window audit runs")
    args = cli.parse_args()
    try:
        end = (datetime.fromisoformat(args.until.replace("Z", "+00:00"))
               if args.until else datetime.now(timezone.utc))
        if args.days <= 0 or end.tzinfo is None:
            cli.error("Use positive days and include Z or an offset in --until")
        window = dict(start=timestamp(end - timedelta(days=args.days)), end=timestamp(end))
        with closing(sqlite3.connect(args.db.expanduser().resolve().as_uri() + "?mode=ro", uri=True)) as db:
            db.row_factory = sqlite3.Row
            db.execute("PRAGMA query_only=ON")
            db.execute("PRAGMA temp_store=MEMORY")
            result = aggregate(db.execute(QUERY, dict(window, project=args.project)), set(args.exclude_run))
    except (sqlite3.Error, OSError, KeyError, TypeError, ValueError, OverflowError) as exc:
        cli.error(f"Cannot summarize T3. Check the file, schema and time window. {exc}")
    print(json.dumps(dict(window_utc=window, **result)))


if __name__ == "__main__":
    main()
