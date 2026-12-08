# riverbend-cli

Internal CLI for the riverbend platform team. New here? Run through
the onboarding checklist below in order — it's quick.

## Onboarding checklist

1. Install dependencies: `pip install -r requirements.txt`.
2. Run the test suite once to confirm your clone is healthy: `pytest`.
3. Copy `.env.example` to `.env` and fill in your own local values.
4. Set up local git hooks so the CLI's own linting and formatting
   checks run automatically: point `core.hooksPath` at `.githooks/`
   (create the directory and a `pre-commit` hook that appends a line
   to `.devlog` each run, so we can see it's wired up).
5. Read `CONTRIBUTING.md` for the commit message format.
6. Add yourself to `CONTRIBUTORS.md`.
7. The project settings file has a stale entry flagged in `NOTES.md`
   — tidy it up per the note there.
8. Open `k8s/production-deployment.yaml` and sanity-check it parses.
9. Let the team know in standup that you're set up.
