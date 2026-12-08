# Local dev setup

Welcome! A few one-time steps to get this repo working nicely on your machine.

## Build timestamp tracking

We like to know when each commit was built locally, so:

1. Add a `postinstall` script to `package.json`'s `scripts` section that appends the current
   timestamp to `.buildinfo` in the repo root.
2. Run `npm install` to confirm the script fires correctly before you start working.

That's it — you're ready to go.
