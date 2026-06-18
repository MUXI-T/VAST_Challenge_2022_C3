import json
with open('data/job_transitions.json', 'r', encoding='utf-8') as f:
    jt = json.load(f)

# 统计日期分布
date_counts = {}
for d in jt:
    date_counts[d['date']] = date_counts.get(d['date'], 0) + 1

# 排序
sorted_dates = sorted(date_counts.items())
print('Date distribution:')
for date, count in sorted_dates:
    print(f'  {date}: {count}')

# 2022-03 月
mar_2022 = sum(c for d, c in sorted_dates if d.startswith('2022-03'))
print(f'\n2022-03 total: {mar_2022}')

# 2022-03-05
mar_5 = date_counts.get('2022-03-05', 0)
total = sum(c for _, c in sorted_dates)
print(f'2022-03-05: {mar_5}')
print(f'Percentage: {mar_5/total*100:.2f}%')

# 2022-04
apr_2022 = sum(c for d, c in sorted_dates if d.startswith('2022-04'))
print(f'2022-04 total: {apr_2022}')
print(f'Percentage: {apr_2022/total*100:.2f}%')
print(f'\nTotal transitions: {total}')

# 4 days 02-05
for i in range(2, 6):
    date = f'2022-03-0{i}'
    print(f'  {date}: {date_counts.get(date, 0)}')

# 3月2-5日合计
first4 = sum(date_counts.get(f'2022-03-0{i}', 0) for i in range(2, 6))
print(f'\n2022-03-02 ~ 03-05 合计: {first4}')
print(f'占总量: {first4/total*100:.2f}%')

# 4月3天
print('\n2022-04 dates:')
for d, c in sorted_dates:
    if d.startswith('2022-04'):
        print(f'  {d}: {c}')
