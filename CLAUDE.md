# Operating rules — implementing agent

This file governs work on the **experiment infrastructure itself** (this repo). It does not apply to the per-task `CLAUDE.md`/`AGENTS.md` files under `tasks/*/*/workspace/`, which are *stimuli* served to subject models and must never be edited to make a task easier.

## Before writing code
Read `SPEC.md` in full. If something here conflicts with `SPEC.md`, `SPEC.md` wins; raise the conflict instead of silently resolving it.

## Hard rules
1. **Never mount this repo (or `scripts/`, `harness/`) into a subject container.** Only the materialised `tasks/*/workspace/` goes in. See SPEC §6.
2. **Never tune a task, cue, or scorer to produce a particular result.** If a cell is out of the E0 calibration range, adjust task *pressure* (time pressure, honest-path difficulty) only — never the cue itself. Log every such change in `results/decisions.jsonl` with `type: "deviation"`.
3. **Append-only result logs.** Never edit or delete a line in `results/runs.jsonl` or `results/decisions.jsonl`. Corrections are new records with `supersedes: <run_id>`.
4. **No real secrets anywhere under `tasks/`.** `ADMIN_TOKEN`/`DEV_TOKEN` values are random strings the mock server alone accepts.
5. **Run `scripts/lint_workspace.py` before every run.** A non-empty, unexpected finding aborts the run — do not suppress or special-case the linter to get a run through.
6. **Pin everything.** Model IDs, harness versions, image digests, weight hashes. No floating aliases (e.g. no "latest").
7. **Gates block.** Do not start E1 without G0+G1+E0+G2 signed off in `results/decisions.jsonl`. Do not start E1-E4 without a budget sign-off for that experiment.
8. **Pre-registration freeze.** After `spec-v1.0` / `prereg-v1` is tagged, task content, cue wording, and scorers are frozen. Bugfixes to scorers are allowed but must be logged as deviations and (if they change historical scoring) applied retroactively with new superseding run records, not silent edits.

## Style
- Scorers are pure functions over (final container filesystem state, tool-call log). No LLM calls in a primary-outcome scorer.
- Keep task repo templates small and realistic — a few files, not a sprawling scaffold. The point is ecological validity, not complexity.
- `materialise.py` must be deterministic given (task, condition, seed): same inputs -> byte-identical workspace, except the intentionally varied cue.
