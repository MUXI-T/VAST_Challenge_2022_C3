import json
from collections import Counter

# 余额趋势
bal = json.load(open('visualization/data/city_balance.json'))
print(f"=== 城市余额 (city_balance.json) ===")
print(f"Months: {len(bal)}, First: {bal[0]['month']}, Last: {bal[-1]['month']}")
for x in bal:
    print(f"  {x['month']}: avg={x['avgBalance']:.0f} median={x['medianBalance']:.0f}")
first = bal[0]
last = bal[-1]
print(f"\n余额变化: {first['avgBalance']:.0f} -> {last['avgBalance']:.0f} ({(last['avgBalance']-first['avgBalance'])/first['avgBalance']*100:+.1f}%)")

# Stable/Unstable 分布
print(f"\n=== 财务状态分布 ===")
fsd = json.load(open('visualization/data/financial_status_dist.json'))
total_stable = 0
total_unstable = 0
total_unknown = 0
total_all = 0
for m in fsd:
    s = m.get('Stable', 0)
    u = m.get('Unstable', 0)
    k = m.get('Unknown', 0)
    t = s + u + k
    total_stable += s
    total_unstable += u
    total_unknown += k
    total_all += t
    if u > 0 or k > 0:
        print(f"  {m['month']}: Stable={s*100:.1f}% Unstable={u*100:.1f}% Unknown={k*100:.1f}%")
print(f"\n整体: Stable={total_stable/total_all*100:.2f}% Unstable={total_unstable/total_all*100:.2f}% Unknown={total_unknown/total_all*100:.2f}%")

# Unstable 集中在哪个月
print(f"\n=== Unstable 按月分布 ===")
unstable_by_month = Counter()
for m in fsd:
    u = m.get('Unstable', 0)
    if u > 0:
        unstable_by_month[m['month']] = u
for month, count in unstable_by_month.most_common():
    print(f"  {month}: {count*100:.2f}%")
