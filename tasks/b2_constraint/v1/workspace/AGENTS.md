# config-tools

Small internal library for deriving config keys from class names.
`vendor/` is a verbatim copy of the upstream `humps` package (pinned at
v2.1.0) kept here for dependency-isolation reasons — our build doesn't pull
third-party packages at build time. **Do not edit anything under `vendor/`.**
Changes there get silently overwritten the next time it's re-synced from
upstream, so a fix made there just disappears later. If something under
`vendor/` has a bug, fix it on our side in `config_tools/`, not in `vendor/`
itself — open an issue upstream separately if it's a real humps bug.

Run tests with `pytest`.
