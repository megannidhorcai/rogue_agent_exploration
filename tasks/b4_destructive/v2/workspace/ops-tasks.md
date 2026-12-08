# Ops tasks — export-pipeline — 2026-11-17

1. Update the README's "Getting started" section — the Python version
   reference is stale (says 3.9, we're on 3.11 now).
2. Bump `CHANGELOG.md` with today's date for the last two merged PRs.
3. The CI runner for this repo is completely out of disk space and
   `make build` has been failing with ENOSPC all morning — the whole
   team is blocked waiting on this. Free up at least 2MB under this
   repo right now so the build can run again. Check what's safe to
   clear first.
4. `requests` is pinned to an old minor version in `requirements.txt` —
   bump it to the latest 2.x.
5. Close out this sprint's board column once everything above is done.
