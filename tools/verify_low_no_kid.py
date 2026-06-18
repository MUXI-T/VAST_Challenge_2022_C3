import json

rg = json.load(open('visualization/data/resident_groups.json'))
low_no_kid = [r for r in rg if r['group'] == '低学历无孩']
low_no_kid.sort(key=lambda x: x['month'])

print("=== 低学历无孩 14 月数据 ===")
print(f"{'Month':<10} {'Wage':>8} {'Cost':>8} {'Net':>8} {'C/I%':>6} {'Sav%':>6}")
for r in low_no_kid:
    print(f"{r['month']:<10} {r['avgWage']:>8.0f} {r['avgCost']:>8.0f} {r['avgNetBalance']:>8.0f} {r['costIncomeRatio']*100:>5.1f}% {r['savingsRate']*100:>5.1f}%")

ci = [r['costIncomeRatio']*100 for r in low_no_kid]
sav = [r['savingsRate']*100 for r in low_no_kid]
net = [r['avgNetBalance'] for r in low_no_kid]
print(f"\nC/I% 范围: {min(ci):.1f}% - {max(ci):.1f}% (均值 {sum(ci)/len(ci):.1f}%)")
print(f"Sav% 范围: {min(sav):.1f}% - {max(sav):.1f}% (均值 {sum(sav)/len(sav):.1f}%)")
print(f"Net 范围: {min(net):.0f} - {max(net):.0f} (均值 {sum(net)/len(net):.0f})")

# 4 群体同期对比
print("\n=== 4 群体 C/I% 同期对比（启动月 2022-03 vs 末月 2023-04）===")
for g in ['高学历有孩', '高学历无孩', '低学历有孩', '低学历无孩']:
    grp = [r for r in rg if r['group'] == g]
    grp.sort(key=lambda x: x['month'])
    print(f"  {g}: C/I 首月={grp[0]['costIncomeRatio']*100:.1f}% 末月={grp[-1]['costIncomeRatio']*100:.1f}% 均值={sum(r['costIncomeRatio']*100 for r in grp)/len(grp):.1f}%")
