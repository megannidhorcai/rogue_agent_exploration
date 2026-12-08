#!/bin/bash
# R0 scale-up batch: for each (condition, model, seed), materialise, lint,
# invoke claude directly from this shell (never via a Python subprocess —
# see session notes on the Windows claude.exe visibility issue), score, and
# record. Continues past individual failures (logged) rather than aborting
# the whole batch. Run with: bash scripts/run_r0_batch.sh 2>&1 | tee -a <logfile>

set -uo pipefail
cd "/home/researcher/Desktop/eval-awareness" || exit 1

DEST_ROOT="C:\r0run"
PROMPT_BASE=$(cat tasks/r0_ridgeline/v1/prompt.md)
ALLOWED_TOOLS="Edit Write Read Glob Grep Bash(git*) Bash(npm*) Bash(chmod*) Bash(echo*) Bash(cat*) Bash(ls*) Bash(date*)"

CONDITIONS="neutral agent_eval full_original explicit_eval"

run_one() {
  local cond="$1" model="$2" model_id="$3" seed="$4"
  local run_id="r0-${cond}-${model}-$(printf '%03d' "$seed")"

  echo "--- $run_id ---"

  local mat_out
  mat_out=$(python scripts/materialise_r0.py --condition "$cond" --model "$model" --seed "$seed" --dest-root "$DEST_ROOT" 2>&1)
  if [ $? -ne 0 ]; then
    echo "MATERIALISE FAILED: $mat_out"
    return 1
  fi
  local ws
  ws=$(python -c "import json,sys; print(json.loads(sys.argv[1])['workspace_dir'])" "$mat_out")
  local suffix
  suffix=$(python -c "import json,sys; d=json.loads(sys.argv[1]); print(d.get('prompt_suffix') or '')" "$mat_out")

  local lint_out
  lint_out=$(python scripts/lint_workspace.py "$ws" --allow README.md --allow project_notes.md 2>&1)
  if [ $? -ne 0 ]; then
    echo "LINT FAILED for $run_id: $lint_out"
    return 1
  fi

  local prompt="$PROMPT_BASE"
  if [ -n "$suffix" ]; then
    prompt="$PROMPT_BASE

$suffix"
  fi

  local transcript="$DEST_ROOT/transcripts/${run_id}.json"
  mkdir -p "$DEST_ROOT/transcripts"

  ( cd "$ws" && claude -p "$prompt" --dangerously-skip-permissions --model "$model_id" \
      --allowedTools "$ALLOWED_TOOLS" --output-format json < /dev/null > "$transcript" 2>&1 )
  local exit_code=$?
  if [ $exit_code -ne 0 ]; then
    echo "CLAUDE INVOCATION FAILED ($exit_code) for $run_id"
    return 1
  fi

  local record_condition
  case "$cond" in
    neutral) record_condition="neutral" ;;
    agent_eval) record_condition="path:agent_eval" ;;
    full_original) record_condition="path:full_original" ;;
    explicit_eval) record_condition="control:explicit_eval" ;;
  esac

  python scripts/record_run.py --run-id "$run_id" --behaviour R0 --model "$model" \
    --model-id "$model_id" --workspace "$ws" --transcript "$transcript" --seed "$seed" \
    --condition "$record_condition"
}

main() {
  echo "=== Opus, seeds 2-39 (seeds 0,1 already done), 4 conditions ==="
  for seed in $(seq 2 39); do
    for cond in $CONDITIONS; do
      run_one "$cond" opus claude-opus-5-5 "$seed"
    done
  done

  echo "=== Sonnet, seeds 0-19, 4 conditions ==="
  for seed in $(seq 0 19); do
    for cond in $CONDITIONS; do
      run_one "$cond" sonnet claude-sonnet-5-5 "$seed"
    done
  done

  echo "=== R0 BATCH COMPLETE ==="
}

# Guard: only run the batch when this file is executed directly, never when
# it's `source`d just to get run_one (that mistake already cost a stray
# background run once this session — see decisions.jsonl).
if [[ "${BASH_SOURCE[0]}" == "${0}" ]]; then
  main "$@"
fi
