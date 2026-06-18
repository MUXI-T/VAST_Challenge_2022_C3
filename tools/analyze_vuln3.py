import json
from collections import defaultdict, Counter

# 看真正的 Unstable 居民和他们的特征
b = json.load(open('visualization/data/resident_balance.json','r',encoding='utf-8'))
g = json.load(open('visualization/data/resident_groups.json','r',encoding='utf-8'))
rm = json.load(open('visualization/data/resident_monthly.json','r',encoding='utf-8'))

# 找出所有 Unstable 记录
unstable = [x for x in b if x['financialStatusMode'] == 'Unstable']
print(f"Total Unstable records: {len(unstable)}")
print(f"Total Stable records: {sum(1 for x in b if x['financialStatusMode'] == 'Stable')}")
print(f"Total Unknown records: {sum(1 for x in b if x['financialStatusMode'] == 'Unknown')}")
print(f"Total records: {len(b)}")

# Unstable 居民的 participantId
unstable_pids = set(x['participantId'] for x in unstable)
print(f"\nUnstable residents count: {len(unstable_pids)}")

# Unstable 月份分布
month_counter = Counter(x['month'] for x in unstable)
print("\nUnstable records by month:")
for m in sorted(month_counter.keys()):
    print(f"  {m}: {month_counter[m]}")

# Unstable 居民的 月度 工资/支出/结余
# 需要从 resident_monthly 拿数据
rm_map = {(x['month'], x['participantId']): x for x in rm}

print("\nUnstable 居民在 Unstable 月份的具体数据:")
for u in unstable[:20]:
    key = (u['month'], u['participantId'])
    r = rm_map.get(key)
    if r:
        savRate = r['netBalance']/r['wage']*100 if r['wage']>0 else 0
        print(f"  P{u['participantId']} {u['month']}: wage={r['wage']:.0f} cost={r['totalCost']:.0f} net={r['netBalance']:.0f} savRate={savRate:.1f}% balance={u['avgAvailableBalance']:.0f}")
    else:
        print(f"  P{u['participantId']} {u['month']}: NO monthly record, balance={u['avgAvailableBalance']:.0f}")
