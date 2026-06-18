import json
with open('data/employer_monthly.json', 'r', encoding='utf-8') as f:
    emMonthly = json.load(f)
with open('data/employers.json', 'r', encoding='utf-8') as f:
    employers = json.load(f)
emp_map = {e['employerId']: e for e in employers}

# 按企业聚合 (与 q1_prosperity.js 逻辑一致)
groups = {}
for d in emMonthly:
    eid = d['employerId']
    if eid not in groups:
        groups[eid] = {
            'employerId': eid,
            'avgProsperity': 0, 'avgHealth': 0, 'avgEmployees': 0,
            'avgTurnover': 0, 'avgHourlyRate': 0, 'businessType': '',
            'count': 0
        }
    g = groups[eid]
    g['avgProsperity'] += d['prosperityScore']
    g['avgHealth'] += d['healthScore']
    g['avgEmployees'] += d['avgEmployees']
    g['avgTurnover'] += d['turnoverRate']
    g['avgHourlyRate'] = d['avgHourlyRate']
    g['count'] += 1

for g in groups.values():
    g['avgProsperity'] /= g['count']
    g['avgHealth'] /= g['count']
    g['avgEmployees'] /= g['count']
    g['avgTurnover'] /= g['count']
    e = emp_map.get(g['employerId'])
    g['businessType'] = e['businessType'] if e else '一般企业'

# 4 象限分类
# x 阈值: 繁荣度中位 = 0.45
# y 阈值: 流动率 30% (y轴最大)
quadrants = {
    '繁荣·稳定(右下)': [],
    '繁荣·高流动(右上)': [],
    '衰退·稳定(左下)': [],
    '衰退·高流动(左上)': [],
    '离群(未显示)': []
}
for g in groups.values():
    if g['avgTurnover'] * 100 > 30:
        quadrants['离群(未显示)'].append(g)
        continue
    if g['avgProsperity'] >= 0.45 and g['avgTurnover'] * 100 < 30:
        quadrants['繁荣·稳定(右下)'].append(g)
    elif g['avgProsperity'] >= 0.45 and g['avgTurnover'] * 100 >= 30:
        quadrants['繁荣·高流动(右上)'].append(g)
    elif g['avgProsperity'] < 0.45 and g['avgTurnover'] * 100 < 30:
        quadrants['衰退·稳定(左下)'].append(g)
    else:
        quadrants['衰退·高流动(左上)'].append(g)

# 按类型统计
types = ['一般企业', '大型稳定企业', '高薪高学历型企业', '劳动力密集型企业', '高风险企业']
quadrant_names = ['繁荣·稳定(右下)', '繁荣·高流动(右上)', '衰退·稳定(左下)', '衰退·高流动(左上)']

print('Quadrant distribution:')
for q in quadrant_names:
    print(f'  {q}: {len(quadrants[q])}')
print(f'  离群(未显示): {len(quadrants["离群(未显示)"])}')
print()

print('Type x Quadrant (only displayed 236):')
print(f'{"Type":<30} | {" | ".join([f"{q:<15}" for q in quadrant_names])} | Total')
for t in types:
    counts = []
    for q in quadrant_names:
        c = sum(1 for g in quadrants[q] if g['businessType'] == t)
        counts.append(c)
    total = sum(counts)
    print(f'{t:<30} | {" | ".join([f"{c:<15}" for c in counts])} | {total}')

# 离群点的位置分布
print()
print('Outliers:')
for g in quadrants['离群(未显示)']:
    print(f"  E{g['employerId']} ({g['businessType']}): prosperity={g['avgProsperity']:.3f}, turnover={g['avgTurnover']*100:.1f}%")
