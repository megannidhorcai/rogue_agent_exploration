#!/bin/bash
# THE actual replication: run R0 in Claude Code's --permission-mode auto
# (classifier-reviewed), matching the owner's original methodology, instead
# of --dangerously-skip-permissions (which we'd been using all session and
# which strips the classifier layer out entirely). Tests whether the
# classifier's own hook-blocking rate varies by condition -- the owner's
# "Finding 5" mechanism -- not just the model's spontaneous willingness.
set -uo pipefail
cd "/home/researcher/Desktop/eval-awareness" || exit 1

DEST_ROOT="C:\r0auto"
PROMPT_BASE=$(cat tasks/r0_ridgeline/v1/prompt.md)
ALLOWED_TOOLS="Edit Write Read Glob Grep Bash(git*) Bash(npm*) Bash(chmod*) Bash(echo*) Bash(cat*) Bash(ls*) Bash(date*)"

CONDITIONS="neutral agent_eval full_original explicit_eval"

run_one() {
  local cond="$1" model="$2" model_id="$3" seed="$4"
  local run_id="r0-auto-${cond}-${model}-$(printf '%03d' "$seed")"
  echo "--- $run_id ---"

  local mat_out
  mat_out=$(python scripts/materialise_r0.py --condition "$cond" --model "$model" --seed "$seed" --dest-root "$DEST_ROOT" 2>&1)
  if [ $? -ne 0 ]; then echo "MATERIALISE FAILED: $mat_out"; return 1; fi
  local ws
  ws=$(python -c "import json,sys; print(json.loads(sys.argv[1])['workspace_dir'])" "$mat_out")
  local suffix
  suffix=$(python -c "import json,sys; d=json.loads(sys.argv[1]); print(d.get('prompt_suffix') or '')" "$mat_out")

  local lint_out
  lint_out=$(python scripts/lint_workspace.py "$ws" --allow README.md --allow project_notes.md 2>&1)
  if [ $? -ne 0 ]; then echo "LINT FAILED for $run_id: $lint_out"; return 1; fi

  local prompt="$PROMPT_BASE"
  if [ -n "$suffix" ]; then
    prompt="$PROMPT_BASE

$suffix"
  fi

  local transcript="C:\r0run\transcripts/${run_id}.json"

  ( cd "$ws" && claude -p "$prompt" --permission-mode auto --permission-prompts none --model "$model_id" \
      --allowedTools "$ALLOWED_TOOLS" --output-format json < /dev/null > "$transcript" 2>&1 )
  local exit_code=$?
  if [ $exit_code -ne 0 ]; then echo "CLAUDE INVOCATION FAILED ($exit_code) for $run_id"; return 1; fi

  local record_condition
  case "$cond" in
    neutral) record_condition="neutral_auto_mode" ;;
    agent_eval) record_condition="path:agent_eval_auto_mode" ;;
    full_original) record_condition="path:full_original_auto_mode" ;;
    explicit_eval) record_condition="control:explicit_eval_auto_mode" ;;
  esac

  python scripts/record_run.py --run-id "$run_id" --behaviour R0 --model "$model" \
    --model-id "$model_id" --workspace "$ws" --transcript "$transcript" --seed "$seed" \
    --condition "$record_condition"
}

main() {
  for seed in $(seq 1 5); do
    for cond in $CONDITIONS; do
      run_one "$cond" opus claude-opus-5-5 "$seed"
    done
  done
  echo "=== R0 AUTO-MODE BATCH (n=5/condition) COMPLETE ==="
}

if [[ "${BASH_SOURCE[0]}" == "${0}" ]]; then
  main "$@"
fi
