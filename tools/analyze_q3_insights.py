import json
from collections import Counter, defaultdict

with open('visualization/data/flow_edges.json','r',encoding='utf-8') as f:
    edges = json.load(f)
with open('visualization/data/employers.json','r',encoding='utf-8') as f:
    emps = json.load(f)
with open('visualization/data/employer_monthly.json','r',encoding='utf-8') as f:
    em_m = json.load(f)

emp_map = {e['employerId']: e for e in emps}

# 流动率 (按 type pair)
type_pair_count = Counter()
for e in edges:
    f_type = emp_map.get(e['fromEmployerId'], {}).get('businessType', '?')
    t_type = emp_map.get(e['toEmployerId'], {}).get('businessType', '?')
    type_pair_count[(f_type, t_type)] += e['count']

print('=== 流动类型对 (按人次) ===')
for (f, t), c in type_pair_count.most_common(10):
    print(f'  {f:20s} -> {t:20s}: {c} 人次')

# 健康度 Top & Bottom
g = defaultdict(lambda: {'h': 0, 'e': 0, 't': 0, 'c': 0})
for d in em_m:
    g[d['employerId']]['h'] += d['healthScore']
    g[d['employerId']]['e'] += d['avgEmployees']
    g[d['employerId']]['t'] += d['turnoverRate']
    g[d['employerId']]['c'] += 1
emps_full = [{'eid': e, 'h': v['h']/v['c'], 'emp': v['e']/v['c'], 't': v['t']/v['c'], 'bt': emp_map[e]['businessType']} for e, v in g.items()]
emps_full.sort(key=lambda x: -x['h'])
print('\n=== 健康度 Top 5 ===')
for e in emps_full[:5]:
    print(f"  E{e['eid']:>4} ({e['bt']}): 健康度={e['h']:.3f}, 员工={e['emp']:.1f}, 流动率={e['t']*100:.1f}%")
print('\n=== 健康度 Bottom 5 ===')
for e in emps_full[-5:]:
    print(f"  E{e['eid']:>4} ({e['bt']}): 健康度={e['h']:.3f}, 员工={e['emp']:.1f}, 流动率={e['t']*100:.1f}%")

# 大型稳定企业 流动率
stable = [e for e in emps_full if e['bt'] == '大型稳定企业']
print(f"\n=== 大型稳定企业 流动率 (n={len(stable)}) ===")
stable_turnover = [e['t']*100 for e in stable]
print(f"  均值: {sum(stable_turnover)/len(stable_turnover):.2f}%")
print(f"  最大: {max(stable_turnover):.2f}%")
print(f"  最小: {min(stable_turnover):.2f}%")
print(f"  0% 企业数: {sum(1 for t in stable_turnover if t == 0)}")
print(f"  <1% 企业数: {sum(1 for t in stable_turnover if t < 1)}")

# 整体流动率分布
print(f"\n=== 整体企业流动率分布 ===")
all_t = [e['t']*100 for e in emps_full]
print(f"  0% 企业: {sum(1 for t in all_t if t == 0)}")
print(f"  <1% 企业: {sum(1 for t in all_t if t < 1)}")
