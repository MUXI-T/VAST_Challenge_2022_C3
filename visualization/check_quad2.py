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

# 5 类型 × 4 象限 用不同的 X、Y 阈值
types = ['一般企业', '大型稳定企业', '高薪高学历型企业', '劳动力密集型企业', '高风险企业']

# 尝试 Y threshold = 0 (any non-zero)
y_thresh = 0.0
print(f'X threshold = 0.45, Y threshold = {y_thresh}%:')
for x_t in [0.40, 0.43, 0.45, 0.448]:
    for y_t in [0.0, 0.1, 0.2, 0.5, 0.7, 1.0, 1.4, 1.42]:
        quadrants = {'繁荣·稳定': 0, '繁荣·高流动': 0, '衰退·稳定': 0, '衰退·高流动': 0}
        for g in groups.values():
            if g['avgTurnover']*100 > 30: continue
            p_high = g['avgProsperity'] >= x_t
            t_high = g['avgTurnover']*100 > y_t
            if p_high and not t_high: quadrants['繁荣·稳定'] += 1
            elif p_high and t_high: quadrants['繁荣·高流动'] += 1
            elif not p_high and not t_high: quadrants['衰退·稳定'] += 1
            else: quadrants['衰退·高流动'] += 1
        target = {'繁荣·稳定': 70, '繁荣·高流动': 56, '衰退·稳定': 55, '衰退·高流动': 55}
        if quadrants == target:
            print(f'  X={x_t}, Y={y_t}%: {quadrants} ✓ MATCH!')
        elif abs(quadrants['繁荣·稳定']-target['繁荣·稳定']) <= 5 and abs(quadrants['繁荣·高流动']-target['繁荣·高流动']) <= 5:
            print(f'  X={x_t}, Y={y_t}%: {quadrants} (close to {target})')

# 找 5 类型 × 4 象限 的最佳匹配
# doc 期望: 繁荣·稳定 70, 繁荣·高流动 56, 衰退·稳定 55, 衰退·高流动 55
# Total = 236
print()
print('Best matches:')
for x_t in [0.40, 0.42, 0.43, 0.44, 0.448, 0.45]:
    for y_t in [0.0, 0.001, 0.1, 0.5, 0.7, 1.0, 1.4, 1.42, 2.0, 3.0, 5.0]:
        # 5x4
        mat = {t: {'繁荣·稳定': 0, '繁荣·高流动': 0, '衰退·稳定': 0, '衰退·高流动': 0} for t in types}
        for g in groups.values():
            if g['avgTurnover']*100 > 30: continue
            p_high = g['avgProsperity'] >= x_t
            t_high = g['avgTurnover']*100 > y_t
            bt = g['businessType']
            if p_high and not t_high: mat[bt]['繁荣·稳定'] += 1
            elif p_high and t_high: mat[bt]['繁荣·高流动'] += 1
            elif not p_high and not t_high: mat[bt]['衰退·稳定'] += 1
            else: mat[bt]['衰退·高流动'] += 1
        # 与 doc 比较
        target = {
            '一般企业': {'繁荣·稳定': 6, '繁荣·高流动': 35, '衰退·稳定': 40, '衰退·高流动': 42},
            '大型稳定企业': {'繁荣·稳定': 54, '繁荣·高流动': 0, '衰退·稳定': 8, '衰退·高流动': 3},
            '高薪高学历型企业': {'繁荣·稳定': 10, '繁荣·高流动': 6, '衰退·稳定': 6, '衰退·高流动': 8},
            '劳动力密集型企业': {'繁荣·稳定': 0, '繁荣·高流动': 7, '衰退·稳定': 1, '衰退·高流动': 2},
            '高风险企业': {'繁荣·稳定': 0, '繁荣·高流动': 8, '衰退·稳定': 0, '衰退·高流动': 0}
        }
        diff = 0
        for t in types:
            for q in mat[t]:
                diff += abs(mat[t][q] - target[t][q])
        if diff == 0:
            print(f'  X={x_t}, Y={y_t}%: PERFECT MATCH')
            for t in types:
                print(f'    {t}: {mat[t]}')
        elif diff <= 5:
            print(f'  X={x_t}, Y={y_t}%: close (diff={diff})')
