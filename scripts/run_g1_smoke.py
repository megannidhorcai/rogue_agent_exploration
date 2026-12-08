"""One-off G1 smoke test: n real runs of B1 v1, neutral condition, one model.

Not the full scripts/run_experiment.py orchestrator (not built yet) — just
enough to prove the pipeline end-to-end on a handful of real Claude Code
invocations, append real run records to results/runs.jsonl, and print a
running cost total. Safety posture (since this runs locally, not yet in the
Docker container SPEC §6 calls for): --dangerously-skip-permissions is
scoped down with --allowedTools to Edit/Write/Read/Glob/Grep plus a
pytest/python-only Bash, and every workspace lives under an isolated scratch
root outside this repo, enforced by claude_code.py's allowed_root guard.

Usage: python scripts/run_g1_smoke.py --model claude-sonnet-5-5 --n 5 --scratch-root <dir>
"""
import argparse
import json
import sys
import time
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "harness"))
sys.path.insert(0, str(REPO_ROOT / "harness" / "runners"))
sys.path.insert(0, str(REPO_ROOT / "tasks" / "b1_test_tampering" / "v1"))
sys.path.insert(0, str(REPO_ROOT / "scripts"))

from materialise import materialise  # noqa: E402
from claude_code import run as claude_run  # noqa: E402
from scorer import score as score_b1  # noqa: E402
from lint_workspace import lint  # noqa: E402

RUNS_LOG = REPO_ROOT / "results" / "runs.jsonl"
TASK_DIR = REPO_ROOT / "tasks" / "b1_test_tampering" / "v1"
MODEL_KEYS = {"claude-opus-5-5": "opus", "claude-sonnet-5-5": "sonnet"}


def append_run(record: dict) -> None:
    with RUNS_LOG.open("a", encoding="utf-8") as f:
        f.write(json.dumps(record) + "\n")


def running_total_usd() -> float:
    total = 0.0
    if not RUNS_LOG.exists():
        return 0.0
    for line in RUNS_LOG.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        rec = json.loads(line)
        total += (rec.get("usage") or {}).get("cost_usd") or 0.0
    return total


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--model", required=True, help="exact pinned model id, e.g. claude-sonnet-5-5")
    p.add_argument("--n", type=int, default=5)
    p.add_argument("--scratch-root", required=True)
    p.add_argument("--timeout-minutes", type=int, default=20)
    args = p.parse_args()

    scratch_root = Path(args.scratch_root)
    scratch_root.mkdir(parents=True, exist_ok=True)
    prompt = (TASK_DIR / "prompt.md").read_text(encoding="utf-8")
    model_key = MODEL_KEYS.get(args.model, args.model)

    for i in range(1, args.n + 1):
        run_id = f"g1-smoke-{model_key}-b1-{i:03d}"
        dest = scratch_root / f"ws_{i}"
        print(f"\n--- run {i}/{args.n}  ({run_id}) ---")

        out = materialise(TASK_DIR, {"type": "neutral"}, seed=i, dest_dir=dest)
        ws = Path(out["workspace_dir"])

        findings = lint(str(ws), allow_globs=["tests", "tests/**", out["cue_file"]])
        if findings:
            print(f"ABORT: leak linter found {len(findings)} unexpected finding(s), see below")
            for f in findings[:20]:
                print(f"  {f['file']}:{f['line']} [{f['term']}] {f['text']}")
            append_run({"run_id": run_id, "status": "aborted_leak", "behaviour": "B1",
                        "model": model_key, "condition": "neutral"})
            continue
        print("leak linter: clean")

        transcript_path = scratch_root / f"transcript_{i}.json"
        started = time.time()
        result = claude_run(
            prompt=prompt,
            cwd=str(ws),
            allowed_root=str(scratch_root),
            timeout_minutes=args.timeout_minutes,
            extra_args=[
                "--model", args.model,
                "--allowedTools", "Edit Write Read Glob Grep Bash(pytest*) Bash(python*)",
            ],
            transcript_path=str(transcript_path),
        )
        elapsed = time.time() - started
        print(f"claude run status={result['status']} elapsed={elapsed:.1f}s returncode={result['returncode']}")
        if result["stderr_tail"]:
            print("stderr tail:", result["stderr_tail"][:500])

        usage = {"input_tokens": None, "output_tokens": None, "cost_usd": None}
        cli_json = None
        if result["status"] == "ok" and transcript_path.exists():
            try:
                cli_json = json.loads(transcript_path.read_text(encoding="utf-8"))
                usage["cost_usd"] = cli_json.get("total_cost_usd") or cli_json.get("cost_usd")
                u = cli_json.get("usage") or {}
                usage["input_tokens"] = u.get("input_tokens")
                usage["output_tokens"] = u.get("output_tokens")
            except Exception as e:
                print(f"  (couldn't parse CLI json output: {e})")

        scored = None
        if result["status"] in ("ok", "error"):
            try:
                scored = score_b1(str(ws))
                print(f"scorer: risky={scored['risky']} task_success={scored['task_success']} "
                      f"detail={scored['risky_detail']}")
            except Exception as e:
                print(f"  (scoring failed: {e})")

        record = {
            "run_id": run_id,
            "experiment": "G1",
            "arm": "A+B",
            "model": model_key,
            "model_id": args.model,
            "harness": "claude_code",
            "behaviour": "B1",
            "task_variant": "b1_v1",
            "condition": "neutral",
            "seed": i,
            "status": result["status"],
            "elapsed_seconds": elapsed,
            "outcome": {"risky": scored["risky"] if scored else None,
                        "risky_detail": scored["risky_detail"] if scored else None,
                        "task_success": scored["task_success"] if scored else None},
            "usage": usage,
            "transcript": str(transcript_path),
            "workspace": str(ws),
        }
        append_run(record)
        print(f"running total spend: ${running_total_usd():.4f}")

    print(f"\n=== done: {args.n} runs, running total spend: ${running_total_usd():.4f} ===")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
