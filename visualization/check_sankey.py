import json
with open('data/flow_edges.json', 'r', encoding='utf-8') as f:
    edges = json.load(f)
with open('data/employers.json', 'r', encoding='utf-8') as f:
    employers = json.load(f)
emp_map = {e['employerId']: e for e in employers}
pair_counts = {}
for e in edges:
    f = emp_map.get(e['fromEmployerId'])
    t = emp_map.get(e['toEmployerId'])
    if not f or not t: continue
    key = f'{f["businessType"]} -> {t["businessType"]}'
    pair_counts[key] = pair_counts.get(key, 0) + e['count']
total = sum(pair_counts.values())
print('Total flow edges:', total)
print('Total transitions:', len(edges))
print()
sorted_pairs = sorted(pair_counts.items(), key=lambda x: -x[1])
for k, v in sorted_pairs:
    print(f'  {k}: {v} ({v/total*100:.1f}%)')
