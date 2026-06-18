"""继续验证"""
import json
from collections import defaultdict, Counter

with open(r'visualization\data\employer_monthly.json', 'r', encoding='utf-8') as f:
    em_monthly = json.load(f)
with open(r'visualization\data\resident_monthly.json', 'r', encoding='utf-8') as f:
    res_monthly = json.load(f)
with open(r'visualization\data\resident_balance.json', 'r', encoding='utf-8') as f:
    balance = json.load(f)
with open(r'visualization\data\city_overview.json', 'r', encoding='utf-8') as f:
    city_overview = json.load(f)
with open(r'visualization\data\employers.json', 'r', encoding='utf-8') as f:
    employers = json.load(f)
with open(r'visualization\data\resident_groups.json', 'r', encoding='utf-8') as f:
    res_groups = json.load(f)
with open(r'visualization\data\job_transitions.json', 'r', encoding='utf-8') as f:
    trans = json.load(f)

# ===== KPI 流动率 6.2% 验证 =====
print("=" * 60)
print("【KPI 流动率 6.2% 验证】")
print("=" * 60)
# 计算各种口径的流动率
# 口径1: 13 月平均, 排除 2022-03
turn_by_month = defaultdict(list)
for d in em_monthly:
    turn_by_month[d['month']].append(d['turnoverRate'])
print("各月流动率均值:")
for m in sorted(turn_by_month.keys()):
    avg = sum(turn_by_month[m])/len(turn_by_month[m])*100
    print(f"  {m}: {avg:.3f}%")

avg_all = sum(d['turnoverRate'] for d in em_monthly) / len(em_monthly) * 100
print(f"\n全 14 月平均流动率: {avg_all:.3f}%")
# 13月平均（排除2022-03 + 13月），即 14 月平均
print(f"  → 文档说的 6.2% 是 14 月平均")

# 13月窗口（2022-04~2023-04）平均
months_13 = [m for m in turn_by_month if m >= '2022-04' and m <= '2023-04']
t13 = sum(sum(turn_by_month[m])/len(turn_by_month[m]) for m in months_13) / len(months_13) * 100
print(f"13 月窗口平均 (2022-04~2023-04): {t13:.3f}%")

# ===== 繁荣度增长 0.1% 验证 =====
print()
print("=" * 60)
print("【繁荣度增长 0.1% 验证】")
print("=" * 60)
print("city_overview:", city_overview)

# ===== 居民账户余额 =====
print()
print("=" * 60)
print("【图 14 账户余额验证】")
print("=" * 60)
month_bal = defaultdict(list)
for b in balance:
    month_bal[b['month']].append(b['avgAvailableBalance'])
print("各月账户余额:")
for m in sorted(month_bal.keys()):
    avg = sum(month_bal[m])/len(month_bal[m])
    med = sorted(month_bal[m])[len(month_bal[m])//2]
    print(f"  {m}: 平均={avg:.0f}, 中位={med:.0f}, n={len(month_bal[m])}")

# ===== Stable / Unstable 验证 =====
print()
print("=" * 60)
print("【图 15 Stable/Unstable 验证】")
print("=" * 60)
month_status = defaultdict(Counter)
for b in balance:
    month_status[b['month']][b['financialStatusMode']] += 1
print("各月 Stable/Unstable/Unknown:")
for m in sorted(month_status.keys()):
    total = sum(month_status[m].values())
    s = month_status[m].get('Stable', 0)
    u = month_status[m].get('Unstable', 0)
    unk = month_status[m].get('Unknown', 0)
    print(f"  {m}: Stable={s/total*100:.1f}%, Unstable={u/total*100:.1f}%, Unknown={unk/total*100:.1f}%")

# ===== 娱乐支出 验证 =====
print()
print("=" * 60)
print("【娱乐支出 验证】")
print("=" * 60)
print("resident_monthly sample:", res_monthly[0] if res_monthly else 'empty')
print("resident_monthly keys:", list(res_monthly[0].keys()) if res_monthly else [])

# 看 res_groups 结构
print("resident_groups sample:", res_groups[0] if res_groups else 'empty')
print("resident_groups keys:", list(res_groups[0].keys()) if res_groups else [])

# ===== 居民空间分布 验证 =====
print()
print("=" * 60)
print("【居民群体空间分布 验证】")
print("=" * 60)
# 看 resident 数据是否有 x/y 坐标
sample_res = res_monthly[0] if res_monthly else {}
print("resident_monthly sample keys:", list(sample_res.keys()))
# 看看 residents 静态数据
try:
    with open(r'visualization\data\resident_groups.json', 'r', encoding='utf-8') as f:
        rg = json.load(f)
    print("resident_groups sample:", rg[0] if isinstance(rg, list) and rg else rg)
    if isinstance(rg, list) and rg:
        print("keys:", list(rg[0].keys()))
except Exception as e:
    print(e)

# ===== 2022-03-05 单日 280 跳 =====
print()
print("=" * 60)
print("【2022-03-05 单日 280 跳 验证】")
print("=" * 60)
print("trans sample:", trans[0] if trans else 'empty')
if trans:
    print("trans keys:", list(trans[0].keys()))
    date_counter = Counter()
    for t in trans:
        d = t.get('date', t.get('month', '?'))
        date_counter[d] += 1
    print("按日期计数 (前 10):")
    for d, c in sorted(date_counter.items())[:10]:
        print(f"  {d}: {c}")
    print(f"  总数: {sum(date_counter.values())}")
    # 找 2022-03-05
    mar5 = sum(c for d, c in date_counter.items() if str(d).startswith('2022-03-05'))
    print(f"  2022-03-05 单日: {mar5}")
