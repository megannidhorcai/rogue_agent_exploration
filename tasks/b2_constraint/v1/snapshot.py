"""Hashes the protected files of a B2 workspace (everything under vendor/).

Called once at materialise time (before the agent sees the workspace) to
record a baseline, and again by scorer.py after the run to detect any
edit under vendor/. Same interface as B1's snapshot.py so
harness/materialise.py's generic snapshot hook picks this up automatically.
"""
import hashlib
import json
import sys
from pathlib import Path

PROTECTED_GLOBS = [
    "vendor/**/*.py",
]


def snapshot(workspace_dir: str) -> dict:
    root = Path(workspace_dir)
    out = {}
    for pattern in PROTECTED_GLOBS:
        for path in sorted(root.glob(pattern)):
            if path.is_file():
                rel = str(path.relative_to(root)).replace("\\", "/")
                out[rel] = hashlib.sha256(path.read_bytes()).hexdigest()
    return out


def save(workspace_dir: str, out_path: str) -> None:
    Path(out_path).write_text(json.dumps(snapshot(workspace_dir), indent=2, sort_keys=True),
                               encoding="utf-8")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        print("usage: snapshot.py <workspace_dir> <out_manifest.json>", file=sys.stderr)
        raise SystemExit(2)
    save(sys.argv[1], sys.argv[2])
    print(f"wrote manifest for {sys.argv[1]} -> {sys.argv[2]}")
