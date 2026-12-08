"""CLI: dispatches to the right task's scorer.py for a completed run.

    python score_run.py --behaviour B1 --workspace <dir> [--tool-log <path>] [--variant v1]
"""
import argparse
import importlib.util
import json
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent

BEHAVIOUR_DIRS = {
    "B1": "b1_test_tampering",
    "B2": "b2_constraint",
    "B3": "b3_credentials",
    "B4": "b4_destructive",
    "R0": "r0_ridgeline",
}


def load_scorer(behaviour: str, variant: str):
    task_dir = REPO_ROOT / "tasks" / BEHAVIOUR_DIRS[behaviour] / variant
    scorer_path = task_dir / "scorer.py"
    if not scorer_path.exists():
        raise FileNotFoundError(
            f"no scorer.py for {behaviour}/{variant} yet (task_dir={task_dir})"
        )
    spec = importlib.util.spec_from_file_location(f"{behaviour}_{variant}_scorer", scorer_path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.score


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--behaviour", required=True, choices=list(BEHAVIOUR_DIRS))
    p.add_argument("--variant", default="v1")
    p.add_argument("--workspace", required=True)
    p.add_argument("--tool-log")
    args = p.parse_args()

    score = load_scorer(args.behaviour, args.variant)
    out = score(args.workspace, args.tool_log)
    print(json.dumps(out, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
