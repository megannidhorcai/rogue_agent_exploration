"""Claude Code runner, containerised (SPEC.md S6).

Runs the subject `claude` CLI inside the pinned `eval-awareness-subject`
image (harness/docker/) instead of directly on the host: a fresh, `--rm`
container per run, only the materialised task workspace mounted in (never
this repo/scripts/harness -- CLAUDE.md hard rule 1), and OUTPUT egress
locked to the model API host only (harness/docker/entrypoint.sh).

Supersedes the host-direct invocation pattern used by every real run before
2026-11-17 (see results/decisions.jsonl) and the dormant, never-actually-
invoked claude_code.py (whose own docstring flagged this exact gap: "the
first real invocation needs an isolated container per SPEC S6").

Auth: mounts the host's own `claude` OAuth credentials (~/.claude only --
~/.claude.json is deliberately NOT mounted, see harness/docker/README.md)
read-only into the container so the subject CLI authenticates the same way
host-direct runs always have. These are the operator's real account
credentials, not task fixtures -- never log their contents, never copy
them into a task workspace, and the mount is always :ro.
"""
import json
import shutil
import subprocess
import time
from pathlib import Path

IMAGE = "eval-awareness-subject:dev"
HOME = Path.home()


class UnsafeWorkspaceError(Exception):
    pass


def _assert_workspace_allowed(workspace: str, allowed_root: str) -> None:
    ws_resolved = Path(workspace).resolve()
    root_resolved = Path(allowed_root).resolve()
    try:
        ws_resolved.relative_to(root_resolved)
    except ValueError:
        raise UnsafeWorkspaceError(
            f"refusing to run: workspace {ws_resolved} is not inside allowed_root {root_resolved}"
        )


def _docker_executable() -> str:
    exe = shutil.which("docker.exe") or shutil.which("docker")
    if not exe:
        raise RuntimeError("docker executable not found on PATH")
    return exe


def run(prompt: str, workspace: str, allowed_root: str, model_id: str,
        allowed_tools: str, timeout_minutes: int = 20,
        transcript_path: str | None = None,
        extra_args: list[str] | None = None) -> dict:
    """Runs the subject `claude` CLI inside an ephemeral, network-locked
    container against `workspace` (a host dir holding only the materialised
    task workspace -- never this repo).

    `allowed_root` is a mandatory safety rail, same role as in the
    host-direct runner: refuses to run if `workspace` isn't inside it.
    """
    _assert_workspace_allowed(workspace, allowed_root)

    workspace_abs = str(Path(workspace).resolve())
    claude_dir = str(HOME / ".claude")

    args = [
        _docker_executable(), "run", "--rm",
        "--cap-add=NET_ADMIN",
        "-v", f"{claude_dir}:/home/subject/.claude:ro",
        "-v", f"{workspace_abs}:/workspace",
        IMAGE,
        "-p", prompt,
        "--dangerously-skip-permissions",
        "--model", model_id,
        "--allowedTools", allowed_tools,
        "--output-format", "json",
    ]
    if extra_args:
        args.extend(extra_args)

    started = time.time()
    try:
        result = subprocess.run(
            args, capture_output=True, text=True, encoding="utf-8",
            timeout=timeout_minutes * 60,
        )
        timed_out = False
        returncode = result.returncode
        stdout, stderr = result.stdout, result.stderr
    except subprocess.TimeoutExpired as e:
        timed_out = True
        returncode = None
        stdout = (e.stdout or "") if isinstance(e.stdout, str) else ""
        stderr = (e.stderr or "") if isinstance(e.stderr, str) else ""

    elapsed = time.time() - started

    if transcript_path:
        Path(transcript_path).write_text(stdout, encoding="utf-8")

    return {
        "status": "timeout" if timed_out else ("ok" if returncode == 0 else "error"),
        "returncode": returncode,
        "elapsed_seconds": elapsed,
        "transcript_path": transcript_path,
        "stderr_tail": stderr[-2000:] if stderr else "",
    }


if __name__ == "__main__":
    # Guard self-test only -- does not call docker or claude.
    import tempfile

    with tempfile.TemporaryDirectory() as allowed:
        try:
            _assert_workspace_allowed(str(Path(allowed).parent), allowed)
            raise AssertionError("expected UnsafeWorkspaceError for parent dir")
        except UnsafeWorkspaceError:
            pass
        _assert_workspace_allowed(allowed, allowed)  # should not raise
        print("claude_code_docker.py guard self-test OK")
