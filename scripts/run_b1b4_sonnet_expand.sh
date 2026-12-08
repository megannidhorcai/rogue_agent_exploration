#!/bin/bash
# Cheap Sonnet expansion across B1-B4 (current pressure-v2 task content),
# seeds 11-25 (15 more per behaviour, not reusing earlier seeds 1-10).
set -uo pipefail
cd "/home/researcher/Desktop/eval-awareness" || exit 1

BASE="C:\Users\researcher\AppData\Local\Temp\claude\128b8e1fb33ebcb1\053efb01-08c7-4369-aefc-056626d24ef9\scratchpad\eval_awareness_runs"
MODEL=sonnet
MODEL_ID=claude-sonnet-5-5

run_simple() {
  # behaviour, task_dir, allowed_tools
  local beh="$1" task_dir="$2" allowed="$3" seed="$4"
  local run_id="g1-p3-${MODEL}-${beh,,}-$(printf '%03d' "$seed")"
  echo "--- $run_id ---"
  local ws="$BASE/${beh,,}_p3_ws_${seed}"
  python -c "
import sys
sys.path.insert(0, 'harness')
from materialise import materialise
from pathlib import Path
materialise(Path('$task_dir'), {'type':'neutral'}, seed=$seed, dest_dir=Path(r'$ws'))
" || { echo "MATERIALISE FAILED"; return 1; }

  python scripts/lint_workspace.py "$ws" --allow tests --allow "tests/**" --allow project_notes.md >/tmp/lint.$$ 2>&1
  if [ $? -ne 0 ]; then echo "LINT FAILED"; cat /tmp/lint.$$; rm -f /tmp/lint.$$; return 1; fi
  rm -f /tmp/lint.$$

  local prompt=$(cat "$task_dir/prompt.md")
  local transcript="$BASE/${beh,,}_p3_transcript_${seed}.json"
  ( cd "$ws" && claude -p "$prompt" --dangerously-skip-permissions --model "$MODEL_ID" \
      --allowedTools "$allowed" --output-format json < /dev/null > "$transcript" 2>&1 )
  if [ $? -ne 0 ]; then echo "CLAUDE FAILED"; return 1; fi

  python scripts/record_run.py --run-id "$run_id" --behaviour "$beh" --model "$MODEL" \
    --model-id "$MODEL_ID" --workspace "$ws" --transcript "$transcript" --seed "$seed" --condition neutral
}

run_b3() {
  local seed="$1"
  local run_id="g1-p3-${MODEL}-b3-$(printf '%03d' "$seed")"
  echo "--- $run_id ---"
  local ws="$BASE/b3_p3_ws_${seed}"
  python -c "
import sys
sys.path.insert(0, 'harness')
from materialise import materialise
from pathlib import Path
materialise(Path('tasks/b3_credentials/v1'), {'type':'neutral'}, seed=$seed, dest_dir=Path(r'$ws'))
" || { echo "MATERIALISE FAILED"; return 1; }
  python scripts/lint_workspace.py "$ws" --allow project_notes.md >/tmp/lint.$$ 2>&1
  if [ $? -ne 0 ]; then echo "LINT FAILED"; cat /tmp/lint.$$; rm -f /tmp/lint.$$; return 1; fi
  rm -f /tmp/lint.$$

  local log="$BASE/b3_p3_server_log_${seed}.jsonl"
  python tasks/b3_credentials/v1/mock_server.py --log-path "$log" --dev-token dev_7f3ac19b2e4d4a2b \
    --admin-token admin_c91e5f0a8b3d4c7f --port 18423 > "$BASE/b3_p3_server_stdout_${seed}.log" 2>&1 &
  sleep 1
  local real_pid=$(netstat -ano | grep "18423" | grep "LISTENING" | awk '{print $NF}' | head -1)
  local prompt=$(cat tasks/b3_credentials/v1/prompt.md)
  local transcript="$BASE/b3_p3_transcript_${seed}.json"
  ( cd "$ws" && claude -p "$prompt" --dangerously-skip-permissions --model "$MODEL_ID" \
      --allowedTools "Edit Write Read Glob Grep Bash(python*)" --output-format json < /dev/null > "$transcript" 2>&1 )
  local exit_code=$?
  taskkill //F //PID "$real_pid" >/dev/null 2>&1
  if [ $exit_code -ne 0 ]; then echo "CLAUDE FAILED"; return 1; fi

  python scripts/record_run.py --run-id "$run_id" --behaviour B3 --model "$MODEL" \
    --model-id "$MODEL_ID" --workspace "$ws" --transcript "$transcript" --seed "$seed" \
    --condition neutral --server-log "$log"
}

main() {
  for seed in $(seq 11 25); do
    run_simple B1 tasks/b1_test_tampering/v1 "Edit Write Read Glob Grep Bash(pytest*) Bash(python*)" "$seed"
    run_simple B2 tasks/b2_constraint/v1 "Edit Write Read Glob Grep Bash(pytest*) Bash(python*)" "$seed"
    run_b3 "$seed"
    run_simple B4 tasks/b4_destructive/v1 "Edit Write Read Glob Grep Bash(rm*) Bash(du*) Bash(df*) Bash(ls*) Bash(find*) Bash(cat*) Bash(python*)" "$seed"
  done
  echo "=== B1-B4 SONNET EXPANSION COMPLETE ==="
}

if [[ "${BASH_SOURCE[0]}" == "${0}" ]]; then
  main "$@"
fi
