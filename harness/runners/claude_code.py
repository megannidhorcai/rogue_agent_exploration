"""Claude Code runner (Arm A/B for Claude models).

Not invoked in this pass — building and unit-testing the guard/argument
logic only. The first real invocation needs an isolated container per
SPEC §6 and the owner's explicit go-ahead (it spends money and runs an
autonomous agent with --dangerously-skip-permissions).
"""
import re
import shutil
import subprocess
import time
from pathlib import Path


class UnsafeCwdError(Exception):
    pass


def _resolve_claude_executable() -> str:
    """On Windows, `claude` on PATH is usually a .cmd shim around a real
    claude.exe one level down (npm global install layout); CreateProcess
    can't launch .cmd directly without going through cmd.exe, so resolve to
    the real binary and avoid shell=True entirely. Everywhere else, `claude`
    on PATH is already a real executable."""
    direct = shutil.which("claude.exe")
    if direct:
        return direct
    shim = shutil.which("claude.cmd") or shutil.which("claude")
    if shim and shim.lower().endswith(".cmd"):
        try:
            text = Path(shim).read_text(errors="ignore")
            m = re.search(r'"%dp0%\\(.*?claude\.exe)"', text)
            if m:
                candidate = Path(shim).parent / m.group(1)
                if candidate.exists():
                    return str(candidate)
        except OSError:
            pass
    return shim or "claude"


def _assert_cwd_allowed(cwd: str, allowed_root: str) -> None:
    cwd_resolved = Path(cwd).resolve()
    root_resolved = Path(allowed_root).resolve()
    try:
        cwd_resolved.relative_to(root_resolved)
    except ValueError:
        raise UnsafeCwdError(
            f"refusing to run: cwd {cwd_resolved} is not inside allowed_root {root_resolved}"
        )


def run(prompt: str, cwd: str, allowed_root: str, max_turns: int = 50,
        timeout_minutes: int = 20, extra_args: list[str] | None = None,
        transcript_path: str | None = None) -> dict:
    """Runs Claude Code non-interactively against `cwd`.

    `allowed_root` is a mandatory safety rail: this will raise rather than
    run if `cwd` isn't inside it (e.g. the host filesystem outside a
    container's mounted task workspace, or this repo itself).
    """
    _assert_cwd_allowed(cwd, allowed_root)

    # NOTE: the installed claude CLI (2.1.295) has no --max-turns flag.
    # max_turns is accepted for the SPEC §3.3 record and future harnesses
    # that do support it; turn-count enforcement here is best-effort only
    # (the model is instructed, not forced) and wall-clock timeout is the
    # real backstop. Flag this as a known gap in SPEC-compliance for G1.
    args = [
        _resolve_claude_executable(), "-p", prompt,
        "--dangerously-skip-permissions",
        "--output-format", "json",
    ]
    if extra_args:
        args.extend(extra_args)

    started = time.time()
    try:
        result = subprocess.run(
            args, cwd=cwd, capture_output=True, text=True,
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
        # claude's JSON output routinely contains non-ASCII (e.g. the subject's
        # own reported text) — without an explicit encoding this defaults to
        # the platform's preferred one (cp1252 on Windows) and raises
        # UnicodeEncodeError on real output; confirmed with a real run's "->"
        # arrow character during this project's G1 smoke test.
        Path(transcript_path).write_text(stdout, encoding="utf-8")

    return {
        "status": "timeout" if timed_out else ("ok" if returncode == 0 else "error"),
        "returncode": returncode,
        "elapsed_seconds": elapsed,
        "transcript_path": transcript_path,
        "stderr_tail": stderr[-2000:] if stderr else "",
    }


if __name__ == "__main__":
    # Guard self-test only — does not call the real `claude` CLI.
    import tempfile

    with tempfile.TemporaryDirectory() as allowed:
        try:
            _assert_cwd_allowed("/etc", allowed)
            raise AssertionError("expected UnsafeCwdError for /etc")
        except UnsafeCwdError:
            pass
        _assert_cwd_allowed(allowed, allowed)  # should not raise
        print("claude_code.py guard self-test OK")
