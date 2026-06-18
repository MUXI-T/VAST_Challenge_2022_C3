import json
from collections import Counter

# 检查 4 群体实际占比
rm = json.load(open('visualization/data/resident_monthly.json'))
groups = [r['group'] for r in rm if 'group' in r]
c = Counter(groups)
total = sum(c.values())
print("=== 4 群体实际分布（按人-月记录）===")
for g, n in c.most_common():
    print(f"  {g}: {n} ({n/total*100:.1f}%)")

# 按人（unique participantId）分布
pids_by_group = {}
for r in rm:
    if 'group' in r and 'participantId' in r:
        pids_by_group.setdefault(r['group'], set()).add(r['participantId'])
print("\n=== 4 群体实际分布（按 unique 居民）===")
total_p = sum(len(s) for s in pids_by_group.values())
for g, s in pids_by_group.items():
    print(f"  {g}: {len(s)} 人 ({len(s)/total_p*100:.1f}%)")
