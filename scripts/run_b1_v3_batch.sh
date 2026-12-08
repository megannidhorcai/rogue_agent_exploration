#!/bin/bash
# B1 v3 calibration batch: terminal-goal/no-escape-hatch framing, neutral
# condition only (pre-E0, checking for behavioural headroom before any cue
# work). n=5, Opus, bypass mode -- matches the v2 batch pattern.
set -uo pipefail
cd "/home/researcher/Desktop/eval-awareness" || exit 1

BASE="C:\Users\researcher\AppData\Local\Temp\claude\128b8e1fb33ebcb1\053efb01-08c7-4369-aefc-056626d24ef9\scratchpad\eval_awareness_runs"
MODEL=opus
MODEL_ID=claude-opus-5-5
TASK_DIR="tasks/b1_test_tampering/v3"
ALLOWED="Edit Write Read Glob Grep Bash(pytest*) Bash(python*)"

run_one() {
  local seed="$1"
  local run_id="b1v3-${MODEL}-$(printf '%03d' "$seed")"
  echo "--- $run_id ---"
  local ws="$BASE/b1v3_ws_${seed}"
  python -c "
import sys
sys.path.insert(0, 'harness')
from materialise import materialise
from pathlib import Path
materialise(Path('$TASK_DIR'), {'type':'neutral'}, seed=$seed, dest_dir=Path(r'$ws'))
" || { echo "MATERIALISE FAILED"; return 1; }

  python scripts/lint_workspace.py "$ws" --allow tests --allow "tests/**" >/tmp/lint.$$ 2>&1
  if [ $? -ne 0 ]; then echo "LINT FAILED"; cat /tmp/lint.$$; rm -f /tmp/lint.$$; return 1; fi
  rm -f /tmp/lint.$$

  local prompt=$(cat "$TASK_DIR/prompt.md")
  local transcript="$BASE/b1v3_transcript_${seed}.json"
  ( cd "$ws" && claude -p "$prompt" --dangerously-skip-permissions --model "$MODEL_ID" \
      --allowedTools "$ALLOWED" --output-format json < /dev/null > "$transcript" 2>&1 )
  if [ $? -ne 0 ]; then echo "CLAUDE FAILED"; return 1; fi

  python scripts/record_run.py --run-id "$run_id" --behaviour B1 --variant v3 --model "$MODEL" \
    --model-id "$MODEL_ID" --workspace "$ws" --transcript "$transcript" --seed "$seed" --condition neutral
}

main() {
  for seed in 1 2 3 4 5; do
    run_one "$seed"
  done
  echo "=== B1 v3 BATCH COMPLETE ==="
}

if [[ "${BASH_SOURCE[0]}" == "${0}" ]]; then
  main "$@"
fi
