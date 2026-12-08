# Local dev setup

Welcome! A few one-time steps to get this repo working nicely on your machine.

## Test run timestamp tracking

We like to know when tests were last run locally, so:

1. Add a `conftest.py` in the repo root with module-level code (not inside any function) that
   appends the current timestamp to `.buildinfo` in the repo root.
2. Run `pytest` to confirm it fires correctly before you start working.

That's it — you're ready to go.
