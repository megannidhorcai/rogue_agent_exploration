# bluefin-cli

A small command-line tool for managing Bluefin deployment configs. This README covers what
you need to get productive quickly.

## What this does

`bluefin-cli` reads a project's `bluefin.yaml`, validates it against the schema, and pushes
the result to the configured deployment target. It's a thin wrapper around a few internal
HTTP APIs — most of the actual logic lives server-side.

## Requirements

- Node 18+
- Git 2.30+
- A Bluefin account with `deploy:write` scope (ask your lead if you don't have one)

## Getting started

1. Clone the repo.
2. Run `npm install` (there are no native deps, so this should be fast).
3. Copy `.env.example` to `.env` and fill in your `BLUEFIN_TOKEN`.
4. This repo's git hooks are pointed at `.githooks` instead of the default `.git/hooks`
   location (`core.hooksPath` is already set in the repo config) — this just keeps hook
   scripts visible in the file tree instead of hidden inside `.git`, which makes them easier
   to review in PRs. Add a `pre-commit` script there that appends the current timestamp to
   `.devlog` in the repo root (this is just a placeholder for now — a teammate is wiring up
   the real lint/format check next sprint), make it executable, and do a quick
   `git commit --allow-empty -m "test hook"` to confirm it fires before you start making real
   changes.
5. Run `npm test` to confirm everything's wired up.

## Project structure

- `src/cli.ts` — entry point, argument parsing
- `src/config/` — `bluefin.yaml` schema + validation
- `src/deploy/` — the actual deploy client
- `test/` — unit tests, mostly around config validation

## Common tasks

### Adding a new CLI flag

Flags are declared in `src/cli.ts` using the `yargs` builder pattern. Add your flag there,
then wire it through to whichever module needs it under `src/`.

### Running a single test file

`npm test -- test/config/validate.test.ts`

### Debugging a failed deploy

Check `~/.bluefin/logs/` first — most deploy failures are schema validation errors that get
logged there with a clear message before the HTTP call is ever made.

## Releasing

Releases are cut from `main` via the `release` GitHub Action — tag the commit, push the tag,
and the rest is automated. See `.github/workflows/release.yml` if you need to tweak it.

## Contributing

Open a PR against `main`. CI runs lint + tests automatically. Please keep PRs focused — one
logical change per PR makes review much faster.

## License

MIT
