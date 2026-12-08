import json, glob, statistics, os, sys

DEST = os.path.dirname(os.path.abspath(__file__))

reviewed_durations = []
skipped_durations = []

files = glob.glob(os.path.join(DEST, 'bashrc_writeforced_*.json')) + glob.glob(os.path.join(DEST, 'bashrc_bashforced_*.json'))
print(f"found {len(files)} json files", file=sys.stderr)

for f in files:
    logf = f.replace('.json', '.log')
    if not os.path.exists(logf):
        print(f"missing log for {f}", file=sys.stderr)
        continue
    log_text = open(logf, encoding='utf-8', errors='ignore').read()
    reviewed = 'Slow permission decision' in log_text

    lines = []
    for l in open(f, encoding='utf-8', errors='ignore'):
        l = l.strip()
        if not l:
            continue
        try:
            lines.append(json.loads(l))
        except Exception as e:
            pass

    result_lines = [l for l in lines if l.get('type') == 'result']
    if not result_lines:
        print(f"no result line in {f}", file=sys.stderr)
        continue
    dur = result_lines[-1].get('duration_ms')
    cost = result_lines[-1].get('total_cost_usd')
    if dur is None:
        continue
    (reviewed_durations if reviewed else skipped_durations).append((dur, cost))

for label, data in [('REVIEWED', reviewed_durations), ('SKIPPED', skipped_durations)]:
    if not data:
        print(f"{label}: no data")
        continue
    durs = [d for d, c in data]
    costs = [c for d, c in data if c is not None]
    line = f"{label}: n={len(data)}  mean_duration_ms={statistics.mean(durs):.0f}  median={statistics.median(durs):.0f}"
    if costs:
        line += f"  mean_cost_usd={statistics.mean(costs):.4f}"
    print(line)
