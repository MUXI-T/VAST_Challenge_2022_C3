import json
from collections import defaultdict

with open(r'visualization\data\employer_monthly.json', 'r', encoding='utf-8') as f:
    data = json.load(f)

with open(r'visualization\data\employers.json', 'r', encoding='utf-8') as f:
    employers = json.load(f)

biz_map = {e['employerId']: e['businessType'] for e in employers}

groups = defaultdict(lambda: {'turnover_sum': 0, 'prosperity_sum': 0, 'count': 0})
for d in data:
    g = groups[d['employerId']]
    g['turnover_sum'] += d['turnoverRate']
    g['prosperity_sum'] += d['prosperityScore']
    g['count'] += 1

rates = []
for emp_id, g in groups.items():
    rates.append({
        'employerId': emp_id,
        'avgTurnover': g['turnover_sum'] / g['count'],
        'avgProsperity': g['prosperity_sum'] / g['count'],
        'businessType': biz_map.get(emp_id, '一般企业'),
    })

rates.sort(key=lambda x: x['avgTurnover'], reverse=True)
print('流动率 TOP 20 离群企业:')
for r in rates[:20]:
    print(f"  E{r['employerId']:>4}: 流动率={r['avgTurnover']*100:6.1f}%, 繁荣度={r['avgProsperity']:.3f}, 类型={r['businessType']}")

# 流动率超过 30% 的离群点数量
outliers = [r for r in rates if r['avgTurnover'] > 0.30]
print(f'\n流动率 > 30% 的离群点: {len(outliers)} 家')
print(f'其中繁荣度 < 0.45 (衰退): {sum(1 for r in outliers if r["avgProsperity"] < 0.45)} 家')
print(f'其中繁荣度 >= 0.45 (繁荣): {sum(1 for r in outliers if r["avgProsperity"] >= 0.45)} 家')
print(f'总企业数: {len(rates)}')

# 按象限统计
print('\n当前 Y 轴 0~30 范围外的离群点详情:')
for r in outliers:
    quadrant = '左上(衰退·高流动)' if r['avgProsperity'] < 0.45 else '右上(繁荣·高流动)'
    print(f"  E{r['employerId']:>4}: 流动率={r['avgTurnover']*100:6.1f}%, 繁荣度={r['avgProsperity']:.3f}, 类型={r['businessType']:8s} -> {quadrant}")
