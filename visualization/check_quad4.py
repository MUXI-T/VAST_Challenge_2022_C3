import json
with open('data/employer_monthly.json', 'r', encoding='utf-8') as f:
    emMonthly = json.load(f)
with open('data/employers.json', 'r', encoding='utf-8') as f:
    employers = json.load(f)
emp_map = {e['employerId']: e for e in employers}

groups = {}
for d in emMonthly:
    eid = d['employerId']
    if eid not in groups:
        groups[eid] = {'employerId': eid, 'avgProsperity': 0, 'avgTurnover': 0, 'businessType': '', 'count': 0}
    g = groups[eid]
    g['avgProsperity'] += d['prosperityScore']
    g['avgTurnover'] += d['turnoverRate']
    g['count'] += 1

for g in groups.values():
    g['avgProsperity'] /= g['count']
    g['avgTurnover'] /= g['count']
    e = emp_map.get(g['employerId'])
    g['businessType'] = e['businessType'] if e else '一般企业'

# 流动率分布
turnover_dist = {
    '= 0': 0,
    '(0, 1]': 0,
    '(1, 2]': 0,
    '(2, 5]': 0,
    '(5, 10]': 0,
    '(10, 20]': 0,
    '(20, 30]': 0,
    '> 30': 0
}
for g in groups.values():
    t = g['avgTurnover']*100
    if t == 0: turnover_dist['= 0'] += 1
    elif t <= 1: turnover_dist['(0, 1]'] += 1
    elif t <= 2: turnover_dist['(1, 2]'] += 1
    elif t <= 5: turnover_dist['(2, 5]'] += 1
    elif t <= 10: turnover_dist['(5, 10]'] += 1
    elif t <= 20: turnover_dist['(10, 20]'] += 1
    elif t <= 30: turnover_dist['(20, 30]'] += 1
    else: turnover_dist['> 30'] += 1

print('Turnover distribution:')
for k, v in turnover_dist.items():
    print(f'  {k}%: {v}')

# Try with the doc's "15%" markLine for Y (visual middle of 0-30)
print()
print('With X=0.45, Y=0% (any non-zero):')
types = ['一般企业', '大型稳定企业', '高薪高学历型企业', '劳动力密集型企业', '高风险企业']
quads = {t: {'繁荣·稳定': 0, '繁荣·高流动': 0, '衰退·稳定': 0, '衰退·高流动': 0} for t in types}
outliers = 0
for g in groups.values():
    t_pct = g['avgTurnover']*100
    if t_pct > 30:
        outliers += 1
        continue
    p_high = g['avgProsperity'] >= 0.45
    t_high = t_pct > 0
    bt = g['businessType']
    if p_high and not t_high: quads[bt]['繁荣·稳定'] += 1
    elif p_high and t_high: quads[bt]['繁荣·高流动'] += 1
    elif not p_high and not t_high: quads[bt]['衰退·稳定'] += 1
    else: quads[bt]['衰退·高流动'] += 1
print(f'  outliers: {outliers}')
for t in types:
    print(f'  {t}: {quads[t]} (sum={sum(quads[t].values())})')

# 验证 doc 中的 5x4 表格
# doc target: 一般(6, 35, 40, 42) | 大型(54, 0, 8, 3) | 高薪(10, 6, 6, 8) | 劳密(0, 7, 1, 2) | 高风险(0, 8, 0, 0)
# 关键问题: 大型稳定企业繁荣·高流动 0 不可能
# 实际: 12 家大型稳定 (E1788 0.458/1.42%, E1770 0.477/1.41%, E887 0.498/1.42%, E397 0.520/1.27%, etc.) 在 繁荣·高流动
# 所以 doc 是错的
