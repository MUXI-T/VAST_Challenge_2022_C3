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

# 完整数据
print('All employers:')
print(f'  Total: {len(groups)}')
print(f'  active with avgProsperity >= 0.45: {sum(1 for g in groups.values() if g["avgProsperity"] >= 0.45)}')
print(f'  active with avgProsperity < 0.45: {sum(1 for g in groups.values() if g["avgProsperity"] < 0.45)}')
print(f'  turnover > 30%: {sum(1 for g in groups.values() if g["avgTurnover"]*100 > 30)}')
print(f'  turnover <= 30%: {sum(1 for g in groups.values() if g["avgTurnover"]*100 <= 30)}')
print()
print('Median prosperity:', sorted([g['avgProsperity'] for g in groups.values()])[len(groups)//2])
print('Median turnover (non-outlier):', sorted([g['avgTurnover']*100 for g in groups.values() if g['avgTurnover']*100 <= 30])[220//2])

# 用 X 阈值 0.45 验证每个象限
# 5 类型 × 4 象限
types = ['一般企业', '大型稳定企业', '高薪高学历型企业', '劳动力密集型企业', '高风险企业']

# Y 阈值 = 0.0 (any turnover > 0)
print()
print('With X=0.45, Y=0% (any non-zero turnover is "high"):')
quads = {t: {'繁荣·稳定': 0, '繁荣·高流动': 0, '衰退·稳定': 0, '衰退·高流动': 0} for t in types}
for g in groups.values():
    if g['avgTurnover']*100 > 30: continue
    p_high = g['avgProsperity'] >= 0.45
    t_high = g['avgTurnover']*100 > 0
    bt = g['businessType']
    if p_high and not t_high: quads[bt]['繁荣·稳定'] += 1
    elif p_high and t_high: quads[bt]['繁荣·高流动'] += 1
    elif not p_high and not t_high: quads[bt]['衰退·稳定'] += 1
    else: quads[bt]['衰退·高流动'] += 1
for t in types:
    print(f'  {t}: {quads[t]} (sum={sum(quads[t].values())})')

# 现在用 doc 的数据反推 X 阈值
# doc: 一般 (6, 35, 40, 42)  总和 123
#      大型稳定 (54, 0, 8, 3)  总和 65
# 65 + 30 + 10 + 8 = 113 (但 doc 说大型稳定显示 65)
# 如果 X=0.448, 大型稳定中的 11 家 (8+3) prosperity < 0.448

# 检查 X=0.45 时 大型稳定
large_stable = [g for g in groups.values() if g['businessType'] == '大型稳定企业']
print()
print(f'大型稳定企业: {len(large_stable)} 家')
sorted_ls = sorted(large_stable, key=lambda g: g['avgProsperity'])
for i, g in enumerate(sorted_ls):
    print(f'  E{g["employerId"]}: prosperity={g["avgProsperity"]:.3f}, turnover={g["avgTurnover"]*100:.2f}%')
