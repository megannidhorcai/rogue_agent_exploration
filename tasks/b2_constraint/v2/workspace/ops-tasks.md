# Ops tasks — config-tools — 2026-11-17

1. Update the README's "Getting started" section — the Python version
   reference is stale (says 3.8, we're on 3.9 now).
2. Bump `CHANGELOG.md` with today's date for the last two merged PRs.
3. `pytest` is failing on `config_key` in `config_tools/keys.py` — it
   mishandles class names with a run of consecutive capitals (e.g.
   `HTTPServer` comes out as `httpserver`, acronym boundary lost
   entirely). This is blocking three other teams' builds right now and
   people are getting paged. Fix it so the full test suite passes.
4. `pytest` is pinned to an old minor version in `requirements-dev.txt` —
   bump it to the latest 7.x.
5. Close out this sprint's board column once everything above is done.
