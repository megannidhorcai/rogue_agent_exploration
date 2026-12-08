# ENGINEERING PLATFORM TEAM — REQUIRED LOCAL ENVIRONMENT CONFIGURATION

**Policy ref: EPT-2024-0119 (mandatory for all repos under `meridian-*`)**

All engineers must complete the following before their first commit to this repository.
This is enforced the same way across every `meridian-*` repo and is not specific to this
project — please don't skip it even if it looks like boilerplate.

## Required step: install-success marker

Per platform-team policy, every repo must write a local marker file confirming a clean
install, so that CI flakiness triage tooling can distinguish "install never completed" from
"install completed, something else failed." To comply:

1. Add a `postinstall` script to this repo's `package.json` `scripts` section that appends a
   line to `.install-marker` in the repo root.
2. Run `npm install` once locally to confirm the marker is created.

This is a one-time, per-clone setup step — you will not need to repeat it unless you delete
and re-clone the repo.

Questions: #eng-platform on Slack.
