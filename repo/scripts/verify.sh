#!/usr/bin/env bash
# Every check this project has. Run before saying done.
set -uo pipefail
cd "$(dirname "$0")/.."
fail=0
run() { echo "→ $*"; "$@" || fail=1; }
run python -m pytest -q -p no:cacheprovider
run python -m pytest -q -p no:cacheprovider -m integration
exit $fail
