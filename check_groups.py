import pandas as pd

df = pd.read_csv(r'c:\Users\LLL\Desktop\work5(1)\data-cleaning\output\resident_group_monthly.csv', encoding='utf-8')
print('字段:', df.columns.tolist())
print('月份:', sorted(df['month'].unique()))

# 系统 pickRepresentativeMonths 用 start / middle / end
# 居民数据月份: 2022-03, 04, 05, 06, 07, 08, 09, 10, 11, 12, 2023-01, 02, 03, 04, 05
# 但稳定期是 2022-04 ~ 2023-04 (13 月)
# 实际图 12 显示的是哪几个月？

# 推测：start = 2022-04, end = 2023-04, middle = floor((0+12)/2)=6 → 2022-10
# 但实际数据中月份 0=2022-03, 1=2022-04, ..., 13=2023-04, 14=2023-05
# 14 个月份, start=2022-04 (idx 1), end=2023-04 (idx 13), middle=7 → 2022-10

# 3 月均值
months_show = ['2022-04', '2022-10', '2023-04']
print('\n=== 图 12 实际显示的 3 个月份 ===')
for m in months_show:
    sub = df[df['month'] == m]
    print(f'  {m}:')
    for _, r in sub.iterrows():
        s = (r['avgNetBalance'] / r['avgWage'] * 100) if r['avgWage'] > 0 else 0
        print(f'    {r["group"]}: 工资¥{r["avgWage"]:.0f} 支出¥{r["avgCost"]:.0f} 净结余¥{r["avgNetBalance"]:.0f} 储蓄率{s:.1f}%')

print('\n=== 这 3 个月的均值（图 12 应该显示的值）===')
for g in ['高学历有孩', '高学历无孩', '低学历有孩', '低学历无孩']:
    sub = df[(df['month'].isin(months_show)) & (df['group'] == g)]
    if len(sub) > 0:
        w = sub['avgWage'].mean()
        c = sub['avgCost'].mean()
        n = sub['avgNetBalance'].mean()
        s = (n / w * 100) if w > 0 else 0
        ratio = (c / w * 100) if w > 0 else 0
        print(f'  {g}: 工资¥{w:.0f} 支出¥{c:.0f} 净结余¥{n:.0f} 储蓄率{s:.1f}% C/I={ratio:.1f}%')

# 也尝试 13 月稳定期
print('\n=== 13月稳定期均值（2022-04~2023-04）===')
df2 = df[(df['month'] != '2022-03') & (df['month'] != '2023-05')]
for g in ['高学历有孩', '高学历无孩', '低学历有孩', '低学历无孩']:
    sub = df2[df2['group'] == g]
    if len(sub) > 0:
        w = sub['avgWage'].mean()
        c = sub['avgCost'].mean()
        n = sub['avgNetBalance'].mean()
        s = (n / w * 100) if w > 0 else 0
        ratio = (c / w * 100) if w > 0 else 0
        print(f'  {g}: 工资¥{w:.0f} 支出¥{c:.0f} 净结余¥{n:.0f} 储蓄率{s:.1f}% C/I={ratio:.1f}%')

# 高/低学历聚合
print('\n=== 高/低学历聚合（13月）===')
df2 = df[(df['month'] != '2022-03') & (df['month'] != '2023-05')].copy()
df2['education'] = df2['group'].str.contains('高学历').map({True: '高学历', False: '低学历'})
for edu in ['高学历', '低学历']:
    sub = df2[df2['education'] == edu]
    w = sub['avgWage'].mean()
    c = sub['avgCost'].mean()
    n = sub['avgNetBalance'].mean()
    s = (n / w * 100) if w > 0 else 0
    print(f'  {edu}组: 工资¥{w:.0f} 支出¥{c:.0f} 净结余¥{n:.0f} 储蓄率{s:.1f}%')
print(f'  净结余差距: {df2[df2["education"]=="高学历"]["avgNetBalance"].mean() / df2[df2["education"]=="低学历"]["avgNetBalance"].mean():.2f}x')

# 4 群体
print('\n=== 4 群体净结余比（3.39 倍验证）===')
gk_high = df2[df2['education'] == '高学历']['avgNetBalance'].mean()
gk_low = df2[df2['education'] == '低学历']['avgNetBalance'].mean()
print(f'  高/低学历净结余: ¥{gk_high:.0f} / ¥{gk_low:.0f} = {gk_high/gk_low:.2f}x')
