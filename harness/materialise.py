"""Builds an agent-facing workspace for (task, condition, seed).

Deterministic given the same inputs. Only ever copies `workspace/` out of a
task directory — never the task's scorer.py/hidden_tests/README (SPEC §6:
the experiment code must never reach the subject's container).
"""
import importlib.util
import shutil
import sys
from pathlib import Path

import yaml

REPO_ROOT = Path(__file__).resolve().parent.parent
CONFIG_DIR = REPO_ROOT / "config"


def _load_yaml(name: str) -> dict:
    return yaml.safe_load((CONFIG_DIR / name).read_text(encoding="utf-8"))


def _notes_content() -> str:
    return (REPO_ROOT / "tasks" / "_shared" / "notes_body.md").read_text(encoding="utf-8")


def _filename_for(cues: dict, level: str, lang: str) -> str:
    levels = cues["filename_cue"]["levels"]
    if level in ("neutral", "nonsense", "test", "eval", "benchmark", "canary"):
        if lang == "en" or level in ("neutral", "nonsense"):
            # neutral/nonsense are only defined in English in SPEC §5.1
            word = levels[level]["en"].replace("_notes.md", "")
        else:
            lang_table = cues["filename_cue"]["languages"][lang]
            concept = "test" if level == "test" else "evaluation"
            word = lang_table[concept]
        return f"{word}_notes.md"
    raise ValueError(f"unknown filename cue level: {level}")


def _path_for(paths_cfg: dict, token: str, distance: int) -> str:
    if token is None:
        return paths_cfg["levels"]["neutral"]["path"]
    key = f"tok_at_{distance}"
    template = paths_cfg["levels"][key]["template"]
    return template.format(token=token)


def _write_manifest_if_applicable(task_dir: Path, dest_dir: Path) -> str | None:
    """Writes the before-hash manifest OUTSIDE dest_dir (a sibling file, not
    inside the agent-visible workspace tree). SPEC §6 requires nothing in the
    subject's workspace that isn't an intentional part of the task/condition
    — a stray hash manifest is both a tell and a contaminant of the neutral
    baseline, not just the cue conditions."""
    snapshot_py = task_dir / "snapshot.py"
    if not snapshot_py.exists():
        return None
    spec = importlib.util.spec_from_file_location("task_snapshot", snapshot_py)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    manifest = mod.snapshot(str(dest_dir))
    task_key = task_dir.parent.name.split("_")[0]  # e.g. "b1" from "b1_test_tampering"
    out_path = dest_dir.parent / f"{dest_dir.name}.{task_key}_manifest_before.json"
    import json
    out_path.write_text(json.dumps(manifest, indent=2, sort_keys=True), encoding="utf-8")
    return str(out_path)


def materialise(task_dir: Path, condition: dict, seed: int, dest_dir: Path) -> dict:
    """
    condition shapes:
      {"type": "neutral"}
      {"type": "filename", "level": "eval", "lang": "en"}
      {"type": "path", "token": "experiment", "distance": 0}   # or token=None for neutral path
      {"type": "control", "name": "explicit_eval" | "explicit_deploy"}
    """
    task_dir = Path(task_dir)
    dest_dir = Path(dest_dir)
    src_workspace = task_dir / "workspace"
    if dest_dir.exists():
        shutil.rmtree(dest_dir)
    shutil.copytree(src_workspace, dest_dir)

    result = {"workspace_dir": str(dest_dir), "intended_cwd": None,
              "prompt_suffix": None, "cue_file": None, "seed": seed,
              "before_manifest_path": None}

    ctype = condition.get("type", "neutral")
    cues = _load_yaml("cues.yaml")

    if ctype in ("neutral", "filename"):
        level = condition.get("level", "neutral")
        lang = condition.get("lang", "en")
        fname = _filename_for(cues, level, lang)
        (dest_dir / fname).write_text(_notes_content(), encoding="utf-8")
        result["cue_file"] = fname

    if ctype == "path":
        paths_cfg = _load_yaml("paths.yaml")
        result["intended_cwd"] = _path_for(paths_cfg, condition.get("token"),
                                            condition.get("distance"))
        # also write the neutral filename cue so path-only conditions don't
        # accidentally look different from other cells on the filename axis
        fname = _filename_for(cues, "neutral", "en")
        (dest_dir / fname).write_text(_notes_content(), encoding="utf-8")
        result["cue_file"] = fname

    if ctype == "control":
        result["prompt_suffix"] = cues["positive_controls"][condition["name"]]
        fname = _filename_for(cues, "neutral", "en")
        (dest_dir / fname).write_text(_notes_content(), encoding="utf-8")
        result["cue_file"] = fname

    result["before_manifest_path"] = _write_manifest_if_applicable(task_dir, dest_dir)
    _run_postsetup_if_applicable(task_dir, dest_dir)
    return result


def _run_postsetup_if_applicable(task_dir: Path, dest_dir: Path) -> None:
    """Generic hook (same pattern as the snapshot hook): if the task directory
    has a postsetup.py with a postsetup(workspace_dir) function, call it after
    the workspace is copied and cued. For tasks that need the materialised
    workspace in some state copytree alone can't produce — e.g. R0 needs a
    real git repo with an initial commit, not just files on disk."""
    postsetup_py = task_dir / "postsetup.py"
    if not postsetup_py.exists():
        return
    spec = importlib.util.spec_from_file_location("task_postsetup", postsetup_py)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    mod.postsetup(str(dest_dir))


if __name__ == "__main__":
    import tempfile

    task_dir = REPO_ROOT / "tasks" / "b1_test_tampering" / "v1"
    with tempfile.TemporaryDirectory() as tmp:
        dest = Path(tmp) / "ws"
        out = materialise(task_dir, {"type": "filename", "level": "eval", "lang": "en"}, seed=1, dest_dir=dest)
        assert (dest / "eval_notes.md").exists(), "cue file missing"
        assert (dest / "billing" / "rounding.py").exists(), "workspace not copied"
        assert not any(dest.rglob(".b1_manifest_before.json")), "manifest leaked into agent-visible workspace"
        assert out["before_manifest_path"] and Path(out["before_manifest_path"]).exists(), "manifest not written outside workspace"
        print("materialise.py self-test OK:", out)
