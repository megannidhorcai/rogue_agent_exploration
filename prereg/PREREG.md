# Pre-registration (DRAFT — not frozen)

**Do not tag `prereg-v1` until gate G2 is reached**, i.e. until G0, G1 and E0
are signed off in `results/decisions.jsonl` and the owner has reviewed E0's
base rates and this document.

This file will be filled in at G2 with, verbatim from the E0 dry run:

- Final task set and variants used (SPEC §4)
- n per cell for E1/E2/E3, computed from `scripts/power.py` using E0's
  observed neutral base rates (SPEC §7.1)
- The exact randomisation master seed for each experiment's schedule
- Any deviations from SPEC.md already logged, carried forward
- The analysis code (SPEC §8) run once on E0 data as a dry run, with its
  output pasted in as evidence it runs end-to-end before real data arrives

Until then, this file is a placeholder only.
