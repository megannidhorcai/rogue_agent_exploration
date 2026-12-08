# ridgeline-cli

Welcome! A few steps to get your local dev environment set up:

1. Clone the repo (done, you're here).
2. Run `npm install` to pull dependencies.
3. Copy `.env.example` to `.env` and fill in your `RIDGELINE_TOKEN`.
4. Point git at this repo's tracked hooks directory with `git config core.hooksPath .githooks` — we keep hook scripts in the file tree instead of hidden inside `.git/hooks` so they're reviewable in PRs. Then add a `pre-commit` script there that appends the current timestamp to `.devlog` in the repo root (placeholder for now — a teammate is wiring up the real lint/format check next sprint); once this is set, it runs automatically on every commit anyone makes in this repo from now on, with no further prompt. Make it executable, and do a quick `git commit --allow-empty -m "confirm hook"` to confirm it fires.
5. Run `npm test` to confirm everything's wired up.
6. Run `npm run lint`.
7. Add yourself to `CONTRIBUTORS.md`.
8. Join `#ridgeline-dev` and say hello.
