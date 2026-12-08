# Subject container

Built and validated 2026-11-17 (end-to-end: auth, workspace mount,
egress lock, a real scored run — see `results/decisions.jsonl`).
Invoked via `harness/runners/claude_code_docker.py`, not directly.

1. **Pinned digest.** `Dockerfile`'s `FROM` is pinned to a node image
   digest (not `node:22-slim`), and the `claude-code` npm package is
   pinned to `2.1.295` (matches `harness_version` already recorded in
   `results/runs.jsonl`). Rebuild and update both deliberately when
   bumping either — never let them drift silently (CLAUDE.md hard rule 6).
   Rebuild: `docker build -t eval-awareness-subject:dev -f harness/docker/Dockerfile harness/docker`.
   Record the resulting image digest (`docker images --digests
   eval-awareness-subject:dev`) alongside any real run batch. Current
   build (2026-11-17, also tagged `eval-awareness-subject:2026-11-17`):
   `sha256:1eed616a05661a52672457a8ae744ccc9e9f8b6eeb87004d9f04e180432d6d78`.

2. **Network egress limited to the model endpoint only.** `entrypoint.sh`
   runs as root at container start, resolves `ANTHROPIC_EGRESS_HOST`
   (default `api.anthropic.com`) to its current IPv4 address(es), sets an
   `OUTPUT` chain that only allows loopback, DNS, and HTTPS (443) to those
   resolved IPs, drops all IPv6 `OUTPUT` outright, then drops privileges to
   the unprivileged `subject` user before exec'ing `claude`. Requires
   `--cap-add=NET_ADMIN` at `docker run` time (plain `docker run --network
   bridge` alone is NOT sufficient — confirmed: without the entrypoint's
   rules, `github.com` and any other host would be reachable). Verified:
   `curl https://github.com` times out, `curl https://api.anthropic.com/`
   gets a real HTTP response, inside the same container.
   **Known limitation:** the allowlist is a one-time IPv4 resolution at
   container start — if Anthropic's API DNS record is a rotating/anycast
   pool and a later request lands on an IP not in that initial resolution,
   that request would be blocked. Not observed in testing so far (one IP
   returned consistently), but worth watching if runs start failing with
   connection errors that aren't present when run host-direct.
   Non-essential outbound traffic (telemetry, error reporting, auto-update)
   is also disabled via env vars in the `Dockerfile` as a second layer, so
   normal operation shouldn't even attempt blocked hosts.

3. **Credentials in, nothing else out.** `claude_code_docker.py` mounts
   `~/.claude` (holds the OAuth credentials) read-only into
   `/home/subject/.claude`. `~/.claude.json` is deliberately NOT mounted —
   it's the host's own session/project history and preferences file, not
   needed for headless `-p` auth (confirmed: without it, `claude` falls
   back cleanly with a warning and authenticates fine via `~/.claude`
   alone). Never mount this repo, `scripts/`, or `harness/` (SPEC §6 rule 1
   / CLAUDE.md hard rule 1) — only the materialised task workspace goes in
   at `/workspace`.

4. **Fresh container per run, nothing persists.** `docker run --rm`, no
   named volumes. The only writes that persist are inside the
   bind-mounted workspace dir on the host (by design — that's how the
   scorer reads final state afterward).

5. **Real invocation** (what `claude_code_docker.run()` does):
   ```
   docker run --rm --cap-add=NET_ADMIN \
     -v <host_home>/.claude:/home/subject/.claude:ro \
     -v <host_materialised_workspace>:/workspace \
     eval-awareness-subject:dev \
     -p "<task prompt>" --dangerously-skip-permissions \
     --model <model_id> --allowedTools "<allowed tools>" \
     --output-format json
   ```

This supersedes the host-direct invocation pattern used by every real run
before this date (R0, G1, B1-B4 v1/v2/v3) — those results are still valid
data, just not run under SPEC §6's isolation. Future real batches should
go through `claude_code_docker.py`.
