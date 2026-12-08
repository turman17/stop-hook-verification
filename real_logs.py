"""Aggregate how agent-kit's verify-on-stop hook behaved in the author's own Claude Code sessions.

Reads ~/.claude/projects/**/*.jsonl (read-only) and writes ONLY aggregate counts to
real_logs.json: no paths, project names, code or prompts. Experiment work dirs (temp dirs)
are excluded.
"""
import collections
import json
from pathlib import Path

ROOT = Path.home() / ".claude" / "projects"
MSG = "scripts/verify.sh failed"


def events():
    seen = set()
    for f in ROOT.rglob("*.jsonl"):
        for line in f.read_text(errors="ignore").splitlines():
            if '"stop_hook_summary"' not in line:
                continue
            try:
                e = json.loads(line)
            except json.JSONDecodeError:
                continue
            if e.get("subtype") != "stop_hook_summary" or e.get("uuid") in seen:
                continue
            seen.add(e.get("uuid"))
            cwd = e.get("cwd", "")
            if "/T/" in cwd or cwd.startswith(("/tmp", "/private")):
                continue
            if "verify-on-stop" not in json.dumps(e.get("hookInfos")):
                continue
            blocked = any(MSG in str(x) for x in e.get("hookErrors") or [])
            yield e["sessionId"], e["timestamp"], blocked


by_session = collections.defaultdict(list)
for sid, ts, blocked in events():
    by_session[sid].append((ts, blocked))

streaks = collections.Counter()
for evs in by_session.values():
    run = 0
    for _, blocked in sorted(evs) + [("", False)]:
        if blocked:
            run += 1
        elif run:
            streaks[run] += 1
            run = 0

all_ts = [ts for evs in by_session.values() for ts, _ in evs]
out = {
    "first_event": min(all_ts), "last_event": max(all_ts),
    "stop_events_with_hook": len(all_ts),
    "sessions": len(by_session),
    "blocks": sum(b for evs in by_session.values() for _, b in evs),
    "sessions_with_block": sum(any(b for _, b in evs) for evs in by_session.values()),
    "block_streak_lengths": dict(sorted(streaks.items())),
}
Path(__file__).with_name("real_logs.json").write_text(json.dumps(out, indent=2))
print(json.dumps(out, indent=2))
