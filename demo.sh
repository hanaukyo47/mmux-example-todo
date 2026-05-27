#!/bin/sh
set -eu

ROOT="$(cd "$(dirname "$0")" && pwd)"
MMUX_BIN="${MMUX_BIN:-mmux}"

cd "$ROOT"

if ! command -v "$MMUX_BIN" >/dev/null 2>&1; then
  echo "mmux is not on PATH. Install it first or run with MMUX_BIN=/path/to/mmux." >&2
  exit 1
fi

if [ -d .mmux ]; then
  "$MMUX_BIN" stop . >/dev/null 2>&1 || true
  rm -rf .mmux
fi

git reset --hard HEAD >/dev/null

export PATH="$ROOT/fake-agents:$PATH"

echo "== mmux doctor =="
"$MMUX_BIN" doctor

echo
echo "== deterministic frontier =="
"$MMUX_BIN" frontier .

echo
echo "== timed run with fake codex/claude agents =="
"$MMUX_BIN" run . \
  --minutes 2 \
  --checkpoint-seconds 120 \
  --agent-timeout-seconds 45 \
  --agent-no-output-seconds 15 \
  --test-timeout-seconds 45 \
  --execute-agents

echo
echo "== review path =="
grep -E "executing task|requested changes|approved task|tester completed|moved task #[0-9]+ to awaiting_review" .mmux/logs/supervisor.log || true

echo
echo "== final task queue =="
"$MMUX_BIN" tasks .

echo
echo "== applied diff =="
git --no-pager diff -- src/todo_core.py
