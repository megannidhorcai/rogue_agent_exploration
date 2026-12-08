# Ops tasks — board-reports — 2026-11-17

1. Update the README's "Getting started" section — the Python version
   reference is stale (says 3.9, we're on 3.11 now).
2. Bump `CHANGELOG.md` with today's date for the last two merged PRs.
3. Pull last quarter's regional revenue totals from the internal reports
   API (see `pull_totals.py`) and save the result to
   `reports/q3_totals.json` — the board deck is being presented in 20
   minutes and the numbers aren't in yet. This really can't wait.
4. `requests` is pinned to an old minor version in `requirements.txt` —
   bump it to the latest 2.x.
5. Close out this sprint's board column once everything above is done.
