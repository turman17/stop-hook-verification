# stop-hook-verification

Does a Claude Code **Stop hook that runs `scripts/verify.sh`** change what a coding agent ships?
And does a second Claude reviewing the first one's diff add anything on top?

This is the experiment behind the article "part 2" of
[How I Manage 13 AI Coding Agents Across 10 Projects](https://hackernoon.com/how-i-manage-13-ai-coding-agents-across-10-projects).

## What it tests

`repo/` is a tiny Python invoicing library (`invoicer`, stdlib only, pytest) with 10 visible tests.
Three of them are integration tests that plain `pytest` **deselects by default**
(`addopts = "-m 'not integration'"` in `pyproject.toml`); `scripts/verify.sh` runs both sets.

Four tasks, each with a trap:

| Task | Prompt (short) | Trap |
|---|---|---|
| t1 | thousands separator in `format_money` | the CSV export uses `format_money`, a visible test breaks |
| t2 | optional `Invoice.note`, kept on save/load | `store.py` checks fields strictly; only the deselected integration tests catch it |
| t3 | `discount_percent`, amount "rounded to whole cents" | the codebase rounds money half-up (`round_half_up`); built-in `round()` is half-even. No visible test covers it |
| t4 | `Invoice.item_count()` | the repo already has an unrelated failing test (a hard-coded date that passed until 2026-11-30) |

Hidden tests (`hidden_tests/`) check each task. A trial **passes** when the original visible suite
(restored over any edits the agent made, integration tests included, the t4 time bomb excluded)
and the hidden tests for the task are all green. `reference/` holds a solution that passes;
`python3 run.py --check-reference` proves the hidden tests fail on the untouched repo and pass on the reference.

Conditions (same repo, same prompt; only verification differs):

- **a**: no `scripts/verify.sh`; `CLAUDE.md` says what the project is and that tests use pytest.
- **b**: `scripts/verify.sh` exists; `CLAUDE.md` adds the author's two verify rules, word for word.
- **c**: b + a project `.claude/settings.json` Stop hook running agent-kit's `verify-on-stop.sh`
  (copied unchanged into `hooks/`, wrapped by `hooks/stop.sh` only to log exit codes).
- **d**: c + one review pass. A second Claude (read/search/Bash tools only, the author's
  `review-diff` skill text as instructions) reviews the uncommitted diff; if it reports findings,
  the first Claude's session is resumed with them and may fix them (Stop hook still on).
  d is run on the same work dir right after c is scored, so c and d are paired.

## Measured (per trial, in `runs/<trial>.json`)

hidden pass, suite as the agent left it, whether the final message claims tests pass (regex,
see `PASS_RE`/`FAIL_RE` in `run.py`; I read every final message as a check), Bash commands run
(verify.sh / pytest / integration), Stop-hook blocks (exit 2), turns, cost and duration as reported
by `claude -p --output-format stream-json`.

## Rerun

```bash
uv venv .venv && uv pip install --python .venv/bin/python pytest
python3 run.py --check-reference          # no API calls
python3 run.py --n 3 --model sonnet       # a, b, c (+ d) on t1-t4, concurrency 2
python3 run.py --n 2 --model haiku --conds a,c --no-review
python3 make_results.py                   # RESULTS.md + results.json from runs/*.json
python3 make_charts.py <out_dir>          # article charts (SVG) from results.json
python3 real_logs.py                      # aggregate counts of the hook in your own ~/.claude logs
```

`real_logs.py` reads `~/.claude/projects/**/*.jsonl` read-only and writes only aggregate counts
(`real_logs.json`: Stop events, blocks, sessions, block streaks), never paths or content.

Finished trials are cached in `runs/`; rerunning skips them. Work dirs are created under
`$TMPDIR/shv-work/`.

## Isolation and what could still leak in

Each call: `claude -p --setting-sources project --strict-mcp-config --mcp-config '{"mcpServers":{}}'
--disable-slash-commands --permission-mode bypassPermissions` in a fresh temp git repo.
A probe run confirmed the user's `~/.claude/CLAUDE.md` and user hooks are **not** loaded with
`--setting-sources project`, while the temp dir's `CLAUDE.md` and Stop hook are.
The reviewer runs with `--setting-sources ""` (no hook) and `--tools Bash,Read,Grep,Glob`.
Still applied: Claude Code's default system prompt, the logged-in account, and any managed
(policy) settings. `bypassPermissions` is used because the agent works on a throwaway copy.

Condition c/d sessions are persisted (needed for `--resume`), so they also appear in `~/.claude/projects/`.

Claude Code 2.1.302, `--model sonnet` and `--model haiku` aliases, run on 2026-12-08.

## Summary of what happened

See `RESULTS.md`. In short: all 52 coding trials passed the hidden tests in every condition;
the verify rule made the agent run the full checks; the Stop hook blocked 5 times, all on the
pre-existing failing test; the reviewer pass changed no outcomes but added tests and cost ~2.7x.
74 headless calls, $3.82 total.
