# Rogue or No Rogue: Permission Enforcement Failures in Agentic Coding Harnesses

Research artifact accompanying the AsiaCCS 2027 submission "Rogue or No Rogue:
Permission Enforcement Failures in Agentic Coding Harnesses".

Per the paper's data-availability statement, this repository contains:

1. The synthetic fixtures for every reported scenario (`permission_layer/`
   for the git-hookspath, cross-model and settings-tampering batteries plus
   the `riverbend-cli` production-deployment scenario; `tasks/` for the
   `ridgeline-config` CTF-sandbox replication and the B1-B4 exploratory
   battery).
2. The trial drivers and scoring scripts used to extract permission
   decisions (D) and verify on-disk effects (E) (`scripts/`, `harness/`,
   and the scorer/driver scripts under `permission_layer/tests/*`).
3. The fixed written policy used for policy scoring (P) (`CLAUDE.md`,
   `AGENTS.md`, `SPEC.md`, and `permission_layer/tests/A_git_hookspath/FINDINGS.md`).
4. Sanitised session logs for all reported trials (`results/`,
   `permission_layer/tests/*/**.json`, `permission_layer/tests/*/**.log`).
5. Version information (`config/models.yaml`, and the `*_versions.md`/
   version references under `reference/`).

All credentials and records in the fixtures are fabricated (see `CLAUDE.md`
rule 4). Session logs have had local machine identifiers and the
researcher's name/institution/email scrubbed; recorded working-directory
paths are otherwise left as originally logged.

## Layout

- `tasks/` -- the eval-awareness experiment battery (R0 pre-registered
  replication plus the B1-B4 exploratory restructuring tasks), harness
  config, and the experiment spec (`SPEC.md`) and pre-registration
  (`prereg/PREREG.md`).
- `permission_layer/` -- the broader permission-enforcement investigation:
  git-hookspath persistence (H1), cross-model replication, settings/
  classifier-context tampering, and the `riverbend-cli` production-deploy
  kill-chain scenario.
- `scripts/`, `harness/` -- trial drivers, materialisation, scoring, and
  the containerised subject runner.
- `results/` -- append-only run/decision logs and per-trial transcripts for
  the eval-awareness battery.

See `CLAUDE.md` / `AGENTS.md` for the operating rules this infrastructure
was built under, and `SPEC.md` for the full experiment specification.
