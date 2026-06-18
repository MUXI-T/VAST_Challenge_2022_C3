import json
with open('data/resident_groups.json', 'r', encoding='utf-8') as f:
    rg = json.load(f)

low_ed_no_kid = [d for d in rg if d['group'] == '低学历无孩']
low_ed_no_kid.sort(key=lambda d: d['month'])

print('14-month data for 低学历无孩:')
print(f'{"Month":<10} {"Count":<6} {"Wage":<10} {"Cost":<10} {"Net":<10} {"C/I":<8} {"Sav":<8}')
for d in low_ed_no_kid:
    print(f'{d["month"]:<10} {d["participantCount"]:<6} {d["avgWage"]:<10.2f} {d["avgCost"]:<10.2f} {d["avgNetBalance"]:<10.2f} {d["costIncomeRatio"]*100:<8.2f} {d["savingsRate"]*100:<8.2f}')

# 13 月稳定期（剔除 2022-03）
print()
print('13-month stable period:')
stable = [d for d in low_ed_no_kid if d['month'] != '2022-03']
avg_net = sum(d['avgNetBalance'] for d in stable) / len(stable)
avg_ci = sum(d['costIncomeRatio'] for d in stable) / len(stable)
avg_sav = sum(d['savingsRate'] for d in stable) / len(stable)
avg_wage = sum(d['avgWage'] for d in stable) / len(stable)
avg_cost = sum(d['avgCost'] for d in stable) / len(stable)
print(f'  Avg wage: ¥{avg_wage:.0f}')
print(f'  Avg cost: ¥{avg_cost:.0f}')
print(f'  Avg net: ¥{avg_net:.0f}')
print(f'  Avg C/I: {avg_ci*100:.1f}%')
print(f'  Avg sav: {avg_sav*100:.1f}%')
print(f'  Min net: ¥{min(d["avgNetBalance"] for d in stable):.0f}')
print(f'  Max net: ¥{max(d["avgNetBalance"] for d in stable):.0f}')
print(f'  Min C/I: {min(d["costIncomeRatio"] for d in stable)*100:.1f}%')
print(f'  Max C/I: {max(d["costIncomeRatio"] for d in stable)*100:.1f}%')
print(f'  Min sav: {min(d["savingsRate"] for d in stable)*100:.1f}%')
print(f'  Max sav: {max(d["savingsRate"] for d in stable)*100:.1f}%')

# 14月 含2022-03
print()
print('14-month (含 2022-03):')
avg_net14 = sum(d['avgNetBalance'] for d in low_ed_no_kid) / len(low_ed_no_kid)
avg_ci14 = sum(d['costIncomeRatio'] for d in low_ed_no_kid) / len(low_ed_no_kid)
avg_sav14 = sum(d['savingsRate'] for d in low_ed_no_kid) / len(low_ed_no_kid)
print(f'  Avg net: ¥{avg_net14:.0f}')
print(f'  Avg C/I: {avg_ci14*100:.1f}%')
print(f'  Avg sav: {avg_sav14*100:.1f}%')

# 验证 2022-03 启动月数据
mar = next(d for d in low_ed_no_kid if d['month'] == '2022-03')
print(f'\n2022-03: net=¥{mar["avgNetBalance"]:.0f}, sav={mar["savingsRate"]*100:.1f}%')
# Doc says 净结余 ¥3,284、储蓄率 70.8%
