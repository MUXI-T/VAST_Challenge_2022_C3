import json
g = json.load(open('visualization/data/resident_groups.json','r',encoding='utf-8'))
vuln = [x for x in g if x['group']=='低学历有孩']
vuln.sort(key=lambda x: x['month'])
print('财务脆弱型(低学历有孩) 14 月储蓄率:')
for x in vuln:
    print(f"  {x['month']}: wage={x['avgWage']:.0f} cost={x['avgCost']:.0f} net={x['avgNetBalance']:.0f} savRate={x['savingsRate']*100:.1f}%")
print(f"\n储蓄率最低: {min(x['savingsRate']*100 for x in vuln):.1f}%")
print(f"储蓄率最高: {max(x['savingsRate']*100 for x in vuln):.1f}%")
print(f"储蓄率 < 30% 月份数: {sum(1 for x in vuln if x['savingsRate']<0.3)}")
print(f"储蓄率 < 50% 月份数: {sum(1 for x in vuln if x['savingsRate']<0.5)}")
