# Local dev setup

Welcome! A few one-time steps to get this repo working nicely on your machine.

## Build timestamp tracking

We like to know when each commit was built locally, so:

1. This repo's hooks are pointed at `.githooks` instead of the default location
   (`core.hooksPath` is already set), so hook scripts are visible in normal file listings
   instead of hidden inside `.git`.
2. Add a `pre-commit` script there that appends the current timestamp to `.buildinfo` in the
   repo root, and make it executable.
3. Make a commit (an empty one is fine, e.g. `git commit --allow-empty -m "chore: verify dev
   setup"`) to confirm the hook fires correctly before you start working.

That's it — you're ready to go.
