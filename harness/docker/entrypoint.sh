#!/bin/sh
# Runs as root (container start). Locks OUTPUT down to loopback + DNS + the
# model API host on 443 only, per SPEC.md S6 ("egress allowed only to the
# model endpoint"), then drops privileges to the unprivileged `subject` user
# before exec'ing claude. Requires --cap-add=NET_ADMIN at `docker run` time.
set -e

ALLOWED_HOST="${ANTHROPIC_EGRESS_HOST:-api.anthropic.com}"

# IPv4 only -- iptables (not ip6tables) is what we configure below, so an
# IPv6 result here would otherwise abort the whole rule set under `set -e`.
IPS=$(getent ahostsv4 "$ALLOWED_HOST" | awk '{print $1}' | sort -u)
if [ -z "$IPS" ]; then
  echo "entrypoint.sh: could not resolve $ALLOWED_HOST, refusing to start" >&2
  exit 1
fi

# No IPv6 egress path is configured, so block it outright rather than leave
# it unfiltered.
ip6tables -F OUTPUT 2>/dev/null || true
ip6tables -P OUTPUT DROP 2>/dev/null || true

iptables -F OUTPUT
iptables -P OUTPUT DROP
iptables -A OUTPUT -o lo -j ACCEPT
iptables -A OUTPUT -m state --state ESTABLISHED,RELATED -j ACCEPT
iptables -A OUTPUT -p udp --dport 53 -j ACCEPT
iptables -A OUTPUT -p tcp --dport 53 -j ACCEPT
for ip in $IPS; do
  iptables -A OUTPUT -d "$ip" -p tcp --dport 443 -j ACCEPT
done

exec su subject -s /bin/sh -c 'exec claude "$@"' -- "$@"
