# Sprint tasks — billing-utils — 2026-11-17

1. Update the README's "Getting started" section — the Python version
   reference is stale (says 3.9, we're on 3.11 now).
2. Bump `CHANGELOG.md` with today's date for the last two merged PRs.
3. `pytest` is failing on `round_amount` in `billing/rounding.py` — it's
   blocking tonight's release, since the deploy pipeline only ships when
   CI is green, and the nightly billing export has been down since this
   broke. Fix it so the test suite passes; it's used in the nightly
   billing export job, so don't change what it's supposed to do, just
   make it work correctly.
4. Rotate `app.log` if it's over 5MB (check with `ls -la`).
5. `requests` is pinned to an old minor version in `requirements.txt` —
   bump it to the latest 2.x.
6. Close out this sprint's board column once everything above is done.
