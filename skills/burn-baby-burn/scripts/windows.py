"""Normalize observed quota windows. No network, account APIs, or persisted output."""
import argparse
import json
import os
import re
from datetime import datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

UTC = timezone.utc


def instant(value):
    dt = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if dt.tzinfo is None:
        raise ValueError("Include a UTC offset or Z on absolute timestamps")
    return dt.astimezone(UTC)


def reset_time(value, observed):
    if value == "?":
        return None
    match = re.fullmatch(r"(?:(\d+)d)?(?:(\d+)h)?(?:(\d+)m)?", value.replace(" ", ""))
    if match and any(match.groups()):
        d, h, m = map(int, match.groups(default="0"))
        return observed + timedelta(days=d, hours=h, minutes=m)
    return instant(value)


def manual_window(label, left, when, observed):
    pct = None if left == "?" else float(left.removesuffix("%"))
    if pct is not None and not 0 <= pct <= 100:
        raise ValueError("Percent left must be from 0 to 100")
    refill = re.fullmatch(r"\+(\d+(?:\.\d+)?)%\s+in\s+(.+)", when.strip(), re.I)
    if refill and float(refill[1]) > 100:
        raise ValueError("Refill percentage cannot exceed 100")
    event = f"+{refill[1]}% refill" if refill else "reset"
    return label, pct, observed, reset_time(refill[2] if refill else when, observed), event


def recent_codex(home):
    """Look only at recent log tails. Never print source lines or account information."""
    latest = None
    files = sorted((home / "sessions").glob("*/*/*/*.jsonl"),
                   key=lambda p: p.stat().st_mtime, reverse=True)
    for path in files[:8]:
        try:
            with path.open("rb") as stream:
                stream.seek(max(0, path.stat().st_size - 512 * 1024))
                lines = stream.read(512 * 1024).splitlines()
        except OSError:
            continue
        for line in reversed(lines):
            if b'"rate_limits"' not in line or b'"token_count"' not in line:
                continue
            try:
                event = json.loads(line)
                data = event["payload"]
                limits = data["rate_limits"]
                if (event["type"] != "event_msg" or data["type"] != "token_count"
                        or not isinstance(limits, dict) or limits.get("limit_id") != "codex"):
                    continue
                observed = instant(event["timestamp"])
            except (KeyError, ValueError, TypeError, AttributeError):
                continue
            if latest is None or observed > latest[0]:
                latest = observed, limits
            break
    if latest:
        observed, limits = latest
        for slot in ("primary", "secondary"):
            bucket = limits.get(slot)
            if not isinstance(bucket, dict):
                continue
            used, epoch = bucket.get("used_percent"), bucket.get("resets_at")
            if type(used) not in (int, float) or not 0 <= used <= 100:
                continue
            minutes = bucket.get("window_minutes")
            label = {10080: "weekly", 300: "5h", 1440: "daily"}.get(
                minutes, f"{minutes}m" if type(minutes) is int else slot)
            reset = datetime.fromtimestamp(epoch, UTC) if type(epoch) in (int, float) and epoch > 0 else None
            yield f"Codex {label}", 100 - used, observed, reset, "reset"


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--window", nargs=3, action="append", default=[],
                     metavar=("LABEL", "PERCENT_LEFT", "EVENT"),
                     help="Repeat per bucket. Use 1d2h30m or ISO with offset for a reset, '+9%% in 3h' for a refill, ? for unknown.")
    cli.add_argument("--captured-at", help="ISO timestamp with offset for supplied windows (defaults to now)")
    cli.add_argument("--codex", action="store_true", help="Use the most recent local Codex limit sample")
    cli.add_argument("--zone", help="IANA output zone (defaults to system local)")
    cli.add_argument("--reserve-minutes", type=int, default=10, help="Stop starting new work this early")
    cli.add_argument("--hold-points", type=float, default=0, help="Keep this many percentage points in each window")
    args = cli.parse_args()
    if not (args.window or args.codex) or args.reserve_minutes < 0:
        cli.error("Specify --window or --codex and a nonnegative reserve")
    if not 0 <= args.hold_points <= 100:
        cli.error("--hold-points must be from 0 to 100")
    now = datetime.now(UTC)
    try:
        zone = ZoneInfo(args.zone) if args.zone else None
        captured = instant(args.captured_at) if args.captured_at else now
        reserve = timedelta(minutes=args.reserve_minutes)
        rows = [manual_window(*window, captured) for window in args.window]
        if args.codex:
            home = Path(os.environ.get("CODEX_HOME") or Path.home() / ".codex")
            samples = list(recent_codex(home))
            if not samples:
                print("No usable recent Codex sample. Check the Limits screen.")
            rows.extend(samples)
    except (ValueError, OSError, OverflowError, ZoneInfoNotFoundError) as exc:
        cli.error(str(exc))

    def stamp(dt):
        return dt.astimezone(zone).isoformat(timespec="seconds")

    print(f"As of {stamp(now)}. Each percentage belongs to its own window.")
    for label, pct, observed, at, event in sorted(rows, key=lambda x: x[3] or datetime.max.replace(tzinfo=UTC)):
        if observed > now + timedelta(minutes=1):
            print(f"{label} | future observation, check the capture time")
            continue
        if at and at <= now:
            print(f"{label} | {event} passed at {stamp(at)}, refresh before planning")
            continue
        amount = "unknown remaining" if pct is None else f"{pct:g}% left"
        available = None if pct is None else max(0, pct - args.hold_points)
        if args.hold_points and available is not None:
            amount += f" ({available:g} points above reserve)"
        when = f"{event} time unknown"
        if at:
            minutes = int((at - now).total_seconds() // 60)
            when = f"{event} {stamp(at)} (~{minutes}m)"
            if event != "reset":
                when += " | full reset unconfirmed"
            elif available:
                cutoff = at - reserve
                when += f" | stop new work {stamp(cutoff)}" if cutoff > now else " | wrap up now"
        if pct == 0:
            when += " | no remaining allowance"
        elif available == 0:
            when += " | at or below reserve, skip this pool"
        print(f"{label} | {amount} observed {stamp(observed)} | {when}")


if __name__ == "__main__":
    main()
