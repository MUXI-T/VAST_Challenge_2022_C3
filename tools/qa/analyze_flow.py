"""分析 flowEdges 中涉及的 from/to 企业集合以及 businessType 分布"""
import json
from collections import Counter, defaultdict
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = PROJECT_ROOT / "visualization" / "data"

with (DATA_DIR / "flow_edges.json").open("r", encoding="utf-8") as f:
    edges = json.load(f)

with (DATA_DIR / "employers.json").open("r", encoding="utf-8") as f:
    employers = json.load(f)

emp_map = {e['employerId']: e for e in employers}

# 涉及的 from/to 企业
from_ids = set(e['fromEmployerId'] for e in edges)
to_ids = set(e['toEmployerId'] for e in edges)
all_ids = from_ids | to_ids
print(f'涉及的 from 企业: {len(from_ids)}')
print(f'涉及的 to 企业: {len(to_ids)}')
print(f'所有相关企业: {len(all_ids)}')

# 按 businessType 分组
bt = Counter()
for eid in all_ids:
    e = emp_map.get(int(eid))
    if e:
        bt[e['businessType']] += 1
    else:
        bt['Unknown'] += 1
print()
print('按 businessType 分布:')
for t, c in bt.most_common():
    print(f'  {t}: {c}')

# 边按 from→to 类型对分组
pair_types = Counter()
for e in edges:
    f = emp_map.get(int(e['fromEmployerId']))
    t = emp_map.get(int(e['toEmployerId']))
    if f and t:
        pair_types[(f['businessType'], t['businessType'])] += e['count']
print()
print('Top 15 (from_type, to_type) 流动类型对:')
for (ft, tt), c in pair_types.most_common(15):
    print(f'  {ft} → {tt}: {c} 人')

# 出现最频繁的 from/to
from_freq = Counter()
to_freq = Counter()
for e in edges:
    from_freq[e['fromEmployerId']] += e['count']
    to_freq[e['toEmployerId']] += e['count']
print()
print(f'涉及 {len(edges)} 条边，{sum(e["count"] for e in edges)} 人次')
print()
print('Top 10 流出企业:')
for eid, c in from_freq.most_common(10):
    e = emp_map.get(int(eid))
    bt_ = e['businessType'] if e else '?'
    print(f'  E{int(eid)} ({bt_}): {c} 人流出')
print()
print('Top 10 流入企业:')
for eid, c in to_freq.most_common(10):
    e = emp_map.get(int(eid))
    bt_ = e['businessType'] if e else '?'
    print(f'  E{int(eid)} ({bt_}): {c} 人流入')
