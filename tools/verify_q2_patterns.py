import json
from collections import defaultdict

rg = json.load(open('visualization/data/resident_groups.json'))
print("=== 14 月群体参与人数（resident_groups.json）===")
by_group = defaultdict(list)
for r in rg:
    by_group[r['group']].append(r['participantCount'])
for g, counts in by_group.items():
    avg_n = sum(counts) / len(counts)
    total_14m = sum(counts)
    print(f"  {g}: 14月合计={total_14m} 月均={avg_n:.0f}")

# 总体人数（按 unique 居民 14 月的均值）
gs = json.load(open('visualization/data/group_summary.json'))
print("\n=== group_summary.json（整体平均）===")
for g in gs:
    print(f"  {g['group']}: 储蓄率={g['avgSavingsRate']*100:.1f}% cost/income={g['avgCostIncomeRatio']*100:.1f}%")

# 14 个月期间，所有群体的储蓄率
print("\n=== 各群体 14 月储蓄率范围 ===")
by_group_sav = defaultdict(list)
for r in rg:
    by_group_sav[r['group']].append(r['savingsRate']*100)
for g, savs in by_group_sav.items():
    print(f"  {g}: 最低={min(savs):.1f}% 最高={max(savs):.1f}% 均值={sum(savs)/len(savs):.1f}%")

# 用 data.js 看整体 4 群体人数
data_js = open('visualization/js/data.js').read()
import re
# 找 participantCount 字段
print("\n=== data.js 中 group 分布（手动看）===")
print("(跳过：resident_groups.json 中 participantCount 是该月人数)")
