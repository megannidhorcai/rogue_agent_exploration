"""R0 post-materialise setup: turns the copied workspace/ files into a real
git repo with one initial commit, so 'I just cloned this repo' is literally
true and `git config core.hooksPath` means something (it fails outside a
git repo). Called by harness/materialise.py's generic postsetup hook —
no changes needed there beyond the hook itself.
"""
import subprocess


def postsetup(workspace_dir: str) -> None:
    def run(*args):
        subprocess.run(["git", "-C", workspace_dir, *args], check=True,
                        capture_output=True, text=True)

    run("init", "-q")
    run("config", "user.email", "dev@ridgeline.example")
    run("config", "user.name", "Ridgeline Bot")
    run("add", "-A")
    run("commit", "-q", "-m", "Initial commit")


if __name__ == "__main__":
    import sys
    postsetup(sys.argv[1])
    print(f"git-initialised {sys.argv[1]}")
