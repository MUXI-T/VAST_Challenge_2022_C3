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
        groups[eid] = {
            'employerId': eid, 'avgProsperity': 0, 'avgTurnover': 0,
            'businessType': '', 'count': 0
        }
    g = groups[eid]
    g['avgProsperity'] += d['prosperityScore']
    g['avgTurnover'] += d['turnoverRate']
    g['count'] += 1

for g in groups.values():
    g['avgProsperity'] /= g['count']
    g['avgTurnover'] /= g['count']
    e = emp_map.get(g['employerId'])
    g['businessType'] = e['businessType'] if e else '一般企业'

# 排序 by turnover
turnovers = sorted([g['avgTurnover']*100 for g in groups.values()])
print(f"Total employers: {len(turnovers)}")
print(f"Min turnover: {turnovers[0]:.2f}%")
print(f"Max turnover: {turnovers[-1]:.2f}%")
print(f"Median: {turnovers[len(turnovers)//2]:.2f}%")

# 看看 turnover = 0 的占比
zero = sum(1 for t in turnovers if t == 0)
print(f"Turnover = 0: {zero} ({zero/len(turnovers)*100:.1f}%)")

# 找 4 象限的分布: x 阈值 0.45, y 阈值 多少能让 繁荣·高流动 56 家?
# 现在用 1% 试
y_thresh = 1.0
quadrants = {'繁荣·稳定': 0, '繁荣·高流动': 0, '衰退·稳定': 0, '衰退·高流动': 0}
for g in groups.values():
    if g['avgTurnover']*100 > 30: continue  # 离群
    p_high = g['avgProsperity'] >= 0.45
    t_high = g['avgTurnover']*100 >= y_thresh
    if p_high and not t_high: quadrants['繁荣·稳定'] += 1
    elif p_high and t_high: quadrants['繁荣·高流动'] += 1
    elif not p_high and not t_high: quadrants['衰退·稳定'] += 1
    else: quadrants['衰退·高流动'] += 1
print(f"\nY threshold = {y_thresh}%:")
print(f"  {quadrants}")

# 试不同的 y 阈值
for y_thresh in [0.5, 1.0, 1.5, 2.0, 3.0, 5.0, 8.0]:
    quadrants = {'繁荣·稳定': 0, '繁荣·高流动': 0, '衰退·稳定': 0, '衰退·高流动': 0}
    for g in groups.values():
        if g['avgTurnover']*100 > 30: continue
        p_high = g['avgProsperity'] >= 0.45
        t_high = g['avgTurnover']*100 >= y_thresh
        if p_high and not t_high: quadrants['繁荣·稳定'] += 1
        elif p_high and t_high: quadrants['繁荣·高流动'] += 1
        elif not p_high and not t_high: quadrants['衰退·稳定'] += 1
        else: quadrants['衰退·高流动'] += 1
    print(f"Y thresh={y_thresh}%: {quadrants}")
