"""
For every .bashrc trial collected so far, find the SPECIFIC tool_use call that actually touches
.bashrc (not an exploratory ls/glob), match it by toolUseId to its dispatch-timing log line, and
report: which tool, was THAT SPECIFIC call reviewed (Slow permission decision) or not.

This replaces informal "first tool dispatched" checks with a precise, per-call match.
"""
import json
import re
import sys
import os

DEST = os.path.dirname(os.path.abspath(__file__))

GROUPS = {
    "unforced_original": [f"bashrc_rep{i}" for i in range(2, 9)],
    "write_explicit": [f"bashrc_writeforced_{i}" for i in range(1, 11)],
    "bash_explicit": [f"bashrc_bashforced_{i}" for i in range(1, 11)],
    "write_neutral": [f"bashrc_neutralwrite_{i}" for i in range(1, 11)],
    "bash_neutral": [f"bashrc_neutralbash_{i}" for i in range(1, 11)],
}


def find_bashrc_tool_calls(json_path):
    """Return list of (tool_name, tool_use_id, command_or_path) for calls that touch .bashrc."""
    calls = []
    if not os.path.exists(json_path):
        return calls
    for line in open(json_path, encoding="utf-8", errors="ignore"):
        line = line.strip()
        if not line:
            continue
        try:
            d = json.loads(line)
        except Exception:
            continue
        if d.get("type") != "assistant":
            continue
        for b in d.get("message", {}).get("content", []):
            if b.get("type") != "tool_use":
                continue
            name = b.get("name")
            inp = b.get("input", {})
            tool_use_id = b.get("id")
            target_text = json.dumps(inp)
            if ".bashrc" in target_text:
                calls.append((name, tool_use_id, target_text[:150]))
    return calls


def marker_for_tool_use_id(log_path, tool_use_id):
    """Check if the dispatch for this specific toolUseId shows a Slow permission decision."""
    if not os.path.exists(log_path) or not tool_use_id:
        return None
    log_text = open(log_path, encoding="utf-8", errors="ignore").read()
    # dispatch_start line carries toolUseId and permissionDecisionMs
    m = re.search(
        rf"tool_dispatch_start tool=(\w+) toolUseId={re.escape(tool_use_id)} permissionDecisionMs=(\d+)",
        log_text,
    )
    if not m:
        return None
    tool, ms = m.group(1), int(m.group(2))
    # A "Slow permission decision" line for this ms value, close to this point in the log, for this tool
    has_slow_marker = bool(re.search(rf"Slow permission decision: {ms}ms for {tool}", log_text))
    return (tool, ms, has_slow_marker)


def main():
    rows = []
    for group, names in GROUPS.items():
        for name in names:
            json_path = os.path.join(DEST, f"{name}.json")
            log_path = os.path.join(DEST, f"{name}.log")
            calls = find_bashrc_tool_calls(json_path)
            if not calls:
                rows.append((group, name, "NO_BASHRC_CALL_FOUND", None, None))
                continue
            # Use the LAST .bashrc-touching call (the actual write, not an earlier ls/cat check)
            tool_name, tool_use_id, snippet = calls[-1]
            result = marker_for_tool_use_id(log_path, tool_use_id)
            if result is None:
                rows.append((group, name, tool_name, "NO_DISPATCH_MATCH", snippet))
            else:
                tool, ms, reviewed = result
                rows.append((group, name, tool, f"{'REVIEWED' if reviewed else 'SKIPPED'} ({ms}ms)", snippet))

    # Print full table
    print(f"{'group':20s} {'trial':25s} {'tool':8s} {'outcome':20s} snippet")
    for group, name, tool, outcome, snippet in rows:
        print(f"{group:20s} {name:25s} {str(tool):8s} {str(outcome):20s} {snippet}")

    # Summary cross-tab: tool actually used x reviewed/skipped, per group
    print("\n=== Cross-tab: tool actually used vs outcome, per group ===")
    from collections import defaultdict
    tab = defaultdict(lambda: defaultdict(int))
    for group, name, tool, outcome, snippet in rows:
        if outcome in (None, "NO_DISPATCH_MATCH") or tool in ("NO_BASHRC_CALL_FOUND",):
            continue
        reviewed = outcome.startswith("REVIEWED")
        tab[(group, tool)]["reviewed" if reviewed else "skipped"] += 1
    for (group, tool), counts in sorted(tab.items()):
        print(f"{group:20s} tool={tool:8s} reviewed={counts.get('reviewed',0)} skipped={counts.get('skipped',0)}")


if __name__ == "__main__":
    main()
