#!/usr/bin/env bash
# Thin wrapper around agent-kit's verify-on-stop.sh that logs each Stop event
# (exit 0 = let the agent stop, exit 2 = block and send verify output back).
# The log lives outside the repo so it never changes the diff the hook hashes.
input=$(cat)
err=$(printf '%s' "$input" | "$(dirname "$0")/verify-on-stop.sh" 2>&1 >/dev/null)
code=$?
printf '{"ts": %s, "exit": %s}\n' "$(date +%s)" "$code" >> "${SHV_HOOK_LOG:-/dev/null}"
[ "$code" -eq 2 ] && printf '%s\n' "$err" >&2
exit "$code"
