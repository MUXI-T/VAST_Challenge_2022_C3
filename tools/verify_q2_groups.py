import json

gs = json.load(open('visualization/data/group_summary.json'))

print("=== 4 群体财务指标 ===")
for g in gs:
    print(f"{g['group']}: 工资={g['avgWage']:.0f} 支出={g['avgCost']:.0f} 净结余={g['avgNetBalance']:.0f} "
          f"储蓄率={g['avgSavingsRate']*100:.1f}% cost/income={g['avgCostIncomeRatio']*100:.1f}% "
          f"教育={g['avgEducation']:.0f} 住房={g['avgShelter']:.0f} 食品={g['avgFood']:.0f} 娱乐={g['avgRecreation']:.0f}")

print()
print("=== 工资倍数（vs 低学历有孩） ===")
base = next(g for g in gs if g['group'] == '低学历有孩')
for g in gs:
    print(f"  {g['group']}: 工资 {g['avgWage']/base['avgWage']:.2f}x, 支出 {g['avgCost']/base['avgCost']:.2f}x, "
          f"净结余 {g['avgNetBalance']/base['avgNetBalance']:.2f}x, 储蓄率 {(g['avgSavingsRate']/base['avgSavingsRate']):.2f}x")

print()
print("=== 学历维度（高学历 vs 低学历 平均） ===")
for edu in ['低学历', '高学历']:
    grps = [g for g in gs if g['group'].startswith(edu)]
    avg_wage = sum(g['avgWage'] for g in grps)/len(grps)
    avg_cost = sum(g['avgCost'] for g in grps)/len(grps)
    avg_net = sum(g['avgNetBalance'] for g in grps)/len(grps)
    avg_sav = sum(g['avgSavingsRate'] for g in grps)/len(grps)
    print(f"  {edu}: 工资={avg_wage:.0f} 支出={avg_cost:.0f} 净结余={avg_net:.0f} 储蓄率={avg_sav*100:.1f}%")

print()
print("=== 有孩维度（无孩 vs 有孩 平均） ===")
for kid in ['无孩', '有孩']:
    grps = [g for g in gs if g['group'].endswith(kid)]
    avg_wage = sum(g['avgWage'] for g in grps)/len(grps)
    avg_cost = sum(g['avgCost'] for g in grps)/len(grps)
    avg_net = sum(g['avgNetBalance'] for g in grps)/len(grps)
    avg_sav = sum(g['avgSavingsRate'] for g in grps)/len(grps)
    print(f"  {kid}: 工资={avg_wage:.0f} 支出={avg_cost:.0f} 净结余={avg_net:.0f} 储蓄率={avg_sav*100:.1f}%")
