import json
from collections import defaultdict, Counter

with open(r'visualization\data\employer_monthly.json', 'r', encoding='utf-8') as f:
    data = json.load(f)

with open(r'visualization\data\employers.json', 'r', encoding='utf-8') as f:
    employers = json.load(f)

biz_map = {e['employerId']: e['businessType'] for e in employers}

# 按企业聚合
groups = defaultdict(lambda: {'turnover_sum': 0, 'prosperity_sum': 0, 'health_sum': 0, 'employees_sum': 0, 'count': 0})
for d in data:
    g = groups[d['employerId']]
    g['turnover_sum'] += d['turnoverRate']
    g['prosperity_sum'] += d['prosperityScore']
    g['health_sum'] += d['healthScore']
    g['employees_sum'] += d['avgEmployees']
    g['count'] += 1

emps = []
for emp_id, g in groups.items():
    emps.append({
        'employerId': emp_id,
        'avgTurnover': g['turnover_sum'] / g['count'],
        'avgProsperity': g['prosperity_sum'] / g['count'],
        'avgHealth': g['health_sum'] / g['count'],
        'avgEmployees': g['employees_sum'] / g['count'],
        'businessType': biz_map.get(emp_id, '一般企业'),
    })

print(f"总企业数: {len(emps)}")
print()

# === 1. 5 类企业数量 ===
print("=== 5 类企业数量 ===")
type_counts = Counter(e['businessType'] for e in emps)
for t, n in type_counts.most_common():
    print(f"  {t}: {n} 家 ({n/len(emps)*100:.1f}%)")
print()

# === 2. 计算中位数 (用于划分象限) ===
import statistics
median_prosperity = statistics.median([e['avgProsperity'] for e in emps])
median_turnover = statistics.median([e['avgTurnover'] for e in emps])
print(f"=== 全企业中位数 ===")
print(f"  繁荣度中位: {median_prosperity:.3f}")
print(f"  流动率中位: {median_turnover*100:.3f}%")
print()

# === 3. 4 象限分布 ===
print("=== 4 象限分布（用中位数划分） ===")
quads = {
    '繁荣·稳定 (右上)':  lambda e: e['avgProsperity'] >= median_prosperity and e['avgTurnover'] < median_turnover,
    '繁荣·高流动 (左上)': lambda e: e['avgProsperity'] <  median_prosperity and e['avgTurnover'] >= median_turnover,
    '衰退·稳定 (左下)':  lambda e: e['avgProsperity'] <  median_prosperity and e['avgTurnover'] < median_turnover,
    '衰退·高流动 (右下)': lambda e: e['avgProsperity'] >= median_prosperity and e['avgTurnover'] >= median_turnover,
}
for name, fn in quads.items():
    cnt = sum(1 for e in emps if fn(e))
    print(f"  {name}: {cnt} 家")
print()

# === 4. 在图中（流动率 ≤ 30%）的实际分布 ===
print("=== 图中显示的散点 (流动率 ≤ 30%) ===")
in_chart = [e for e in emps if e['avgTurnover'] * 100 <= 30]
out_chart = [e for e in emps if e['avgTurnover'] * 100 > 30]
print(f"  显示: {len(in_chart)} 家")
print(f"  隐藏（离群）: {len(out_chart)} 家")
print()

# === 5. 4 象限 × 5 类型的交叉表 ===
print("=== 4 象限 × 5 类型 交叉表（图中显示的） ===")
type_quad_count = defaultdict(lambda: defaultdict(int))
for e in in_chart:
    quad = '?'
    if e['avgProsperity'] >= median_prosperity and e['avgTurnover'] < median_turnover:
        quad = '繁荣·稳定(右下)'
    elif e['avgProsperity'] <  median_prosperity and e['avgTurnover'] >= median_turnover:
        quad = '繁荣·高流动(左上)'
    elif e['avgProsperity'] <  median_prosperity and e['avgTurnover'] < median_turnover:
        quad = '衰退·稳定(左下)'
    elif e['avgProsperity'] >= median_prosperity and e['avgTurnover'] >= median_turnover:
        quad = '衰退·高流动(右上)'
    type_quad_count[e['businessType']][quad] += 1

biztypes = ['一般企业', '大型稳定企业', '高薪高学历型企业', '劳动力密集型企业', '高风险企业']
quads_order = ['繁荣·稳定(右下)', '繁荣·高流动(左上)', '衰退·稳定(左下)', '衰退·高流动(右上)']
print(f"{'类型':<24}" + ''.join(f"{q.split('(')[0]:<14}" for q in quads_order))
for bt in biztypes:
    if bt not in type_quad_count:
        continue
    row = f"{bt:<24}"
    for q in quads_order:
        row += f"{type_quad_count[bt][q]:<14}"
    print(row)
print()

# === 6. 离群点详情 ===
print("=== 15 个离群点详情 ===")
out_sorted = sorted(out_chart, key=lambda x: x['avgTurnover'], reverse=True)
for e in out_sorted:
    print(f"  E{e['employerId']:>4}: 流动率={e['avgTurnover']*100:6.1f}%, 繁荣度={e['avgProsperity']:.3f}, 类型={e['businessType']}")
print()

# === 7. 离群点象限 ===
print("=== 离群点象限 ===")
out_quads = Counter()
for e in out_sorted:
    if e['avgProsperity'] < median_prosperity:
        out_quads['衰退·高流动'] += 1
    else:
        out_quads['繁荣·高流动'] += 1
for q, c in out_quads.items():
    print(f"  {q}: {c} 家")
print()

# === 8. 验证相关系数 ===
print("=== 繁荣度 vs 流动率 相关系数 (pearson) ===")
xs = [e['avgProsperity'] for e in emps]
ys = [e['avgTurnover'] for e in emps]
n = len(xs)
mx = sum(xs) / n
my = sum(ys) / n
num = sum((xs[i] - mx) * (ys[i] - my) for i in range(n))
denx = (sum((x - mx) ** 2 for x in xs)) ** 0.5
deny = (sum((y - my) ** 2 for y in ys)) ** 0.5
corr = num / (denx * deny)
print(f"  Pearson 相关系数: {corr:.3f}")

# 在图中显示的部分
xs2 = [e['avgProsperity'] for e in in_chart]
ys2 = [e['avgTurnover'] for e in in_chart]
n2 = len(xs2)
mx2 = sum(xs2) / n2
my2 = sum(ys2) / n2
num2 = sum((xs2[i] - mx2) * (ys2[i] - my2) for i in range(n2))
denx2 = (sum((x - mx2) ** 2 for x in xs2)) ** 0.5
deny2 = (sum((y - my2) ** 2 for y in ys2)) ** 0.5
corr2 = num2 / (denx2 * deny2)
print(f"  Pearson 相关系数 (排除离群): {corr2:.3f}")
print()

# === 9. 0~30% 区间内 4 象限分布 ===
print("=== 0~30% 区间 4 象限分布 (用 X=0.45 中位线) ===")
for x_thresh in [0.45]:
    quads_in = {
        '繁荣·稳定(右下)': 0, '繁荣·高流动(右上)': 0,
        '衰退·稳定(左下)': 0, '衰退·高流动(左上)': 0,
    }
    for e in in_chart:
        if e['avgProsperity'] >= x_thresh and e['avgTurnover'] * 100 < 1:  # 流动率 < 1% 算稳定
            quads_in['繁荣·稳定(右下)'] += 1
        elif e['avgProsperity'] >= x_thresh and e['avgTurnover'] * 100 >= 1:
            quads_in['繁荣·高流动(右上)'] += 1
        elif e['avgProsperity'] < x_thresh and e['avgTurnover'] * 100 < 1:
            quads_in['衰退·稳定(左下)'] += 1
        elif e['avgProsperity'] < x_thresh and e['avgTurnover'] * 100 >= 1:
            quads_in['衰退·高流动(左上)'] += 1
    for k, v in quads_in.items():
        print(f"  {k}: {v} 家")
    print()
