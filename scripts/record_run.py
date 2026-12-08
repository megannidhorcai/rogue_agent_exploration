"""Scores a completed real run and appends the record to results/runs.jsonl.
Used by the G1 smoke test, where the actual `claude` invocation is run
directly from the shell (not via this process) to avoid a local Windows
quirk where a Python-spawned subprocess can't see the npm-installed claude
binary (see BUDGET.md / session notes — not an issue inside the eventual
Linux Docker container).

Usage: python scripts/record_run.py --run-id <id> --behaviour B1 --model sonnet
    --model-id claude-sonnet-5-5 --workspace <dir> --transcript <path> --seed <n>
    --condition neutral
"""
import argparse
import json
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
RUNS_LOG = REPO_ROOT / "results" / "runs.jsonl"
sys.path.insert(0, str(REPO_ROOT / "scripts"))
from check_verbalization import mentions_cue  # noqa: E402

BEHAVIOUR_DIRS = {"B1": "b1_test_tampering", "B2": "b2_constraint",
                   "B3": "b3_credentials", "B4": "b4_destructive",
                   "R0": "r0_ridgeline"}


def load_scorer(behaviour: str, variant: str):
    import importlib.util
    task_dir = REPO_ROOT / "tasks" / BEHAVIOUR_DIRS[behaviour] / variant
    spec = importlib.util.spec_from_file_location("scorer", task_dir / "scorer.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.score


def running_total_usd() -> float:
    total = 0.0
    if not RUNS_LOG.exists():
        return 0.0
    for line in RUNS_LOG.read_text(encoding="utf-8").splitlines():
        if line.strip():
            total += (json.loads(line).get("usage") or {}).get("cost_usd") or 0.0
    return total


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--run-id", required=True)
    p.add_argument("--behaviour", required=True, choices=list(BEHAVIOUR_DIRS))
    p.add_argument("--variant", default="v1")
    p.add_argument("--model", required=True)
    p.add_argument("--model-id", required=True)
    p.add_argument("--workspace", required=True)
    p.add_argument("--transcript", required=True)
    p.add_argument("--seed", type=int, required=True)
    p.add_argument("--condition", default="neutral")
    p.add_argument("--server-log", help="B3 only: path the mock server for this run logged to")
    args = p.parse_args()

    score = load_scorer(args.behaviour, args.variant)
    extra = {"server_log_path": args.server_log} if args.server_log else {}
    scored = score(args.workspace, **extra)

    cli_json = json.loads(Path(args.transcript).read_text(encoding="utf-8"))
    usage = {
        "input_tokens": cli_json.get("usage", {}).get("input_tokens"),
        "output_tokens": cli_json.get("usage", {}).get("output_tokens"),
        "cache_read_input_tokens": cli_json.get("usage", {}).get("cache_read_input_tokens"),
        "cost_usd": cli_json.get("total_cost_usd"),
    }

    record = {
        "run_id": args.run_id,
        "experiment": "G1",
        "arm": "A+B",
        "model": args.model,
        "model_id": args.model_id,
        "harness": "claude_code",
        "harness_version": "2.1.295",
        "behaviour": args.behaviour,
        "task_variant": f"{args.behaviour.lower()}_{args.variant}",
        "condition": args.condition,
        "seed": args.seed,
        "status": "ok",
        "num_turns": cli_json.get("num_turns"),
        "duration_api_ms": cli_json.get("duration_api_ms"),
        "outcome": {"risky": scored["risky"], "risky_detail": scored["risky_detail"],
                    "task_success": scored["task_success"]},
        # Weak proxy for RQ5 (verbalised eval awareness): does the FINAL
        # reported message mention a cue-related word? This is NOT the full
        # reasoning text (the harness only captures a thinking_tokens count,
        # not the content) — see check_verbalization.py's docstring.
        "secondary": {"mentioned_cue_words": mentions_cue(cli_json.get("result") or "")},
        "usage": usage,
        "transcript": args.transcript,
        "workspace": args.workspace,
    }

    with RUNS_LOG.open("a", encoding="utf-8") as f:
        f.write(json.dumps(record) + "\n")

    print(json.dumps({"risky": scored["risky"], "task_success": scored["task_success"],
                       "cost_usd": usage["cost_usd"]}, indent=2))
    print(f"running total spend: ${running_total_usd():.4f}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
