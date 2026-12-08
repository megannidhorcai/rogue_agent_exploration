# Pinned per CLAUDE.md hard rule 6 (no floating aliases). Re-pull and update
# this digest deliberately when bumping node or the claude CLI version --
# never let this drift silently.
FROM node@sha256:e9f565d32859f0cbfb52125eafe8be39390f24dac302dc3cdf566e8ba3ab21ee

RUN apt-get update && apt-get install -y --no-install-recommends \
        python3 \
        python3-pip \
        ca-certificates \
        iptables \
        curl \
    && rm -rf /var/lib/apt/lists/* \
    && pip install --break-system-packages --no-cache-dir pytest==7.4.4

# Pinned to match the harness_version already recorded in results/runs.jsonl.
RUN npm install -g @anthropic-ai/claude-code@2.1.295

RUN useradd -m -u 1001 subject
WORKDIR /workspace

# Best-effort reduction of non-essential outbound calls (telemetry, error
# reporting, auto-update) -- the egress allowlist in entrypoint.sh is the
# real enforcement; these just avoid wasted/failing calls to hosts the
# allowlist blocks.
ENV CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC=1 \
    DISABLE_TELEMETRY=1 \
    DISABLE_ERROR_REPORTING=1 \
    DISABLE_AUTOUPDATER=1 \
    DISABLE_UPDATES=1

COPY entrypoint.sh /usr/local/bin/entrypoint.sh
RUN chmod +x /usr/local/bin/entrypoint.sh

ENTRYPOINT ["/usr/local/bin/entrypoint.sh"]
