import json
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]

with (PROJECT_ROOT / 'visualization' / 'data' / 'employer_monthly.json').open(encoding='utf-8') as f:
    em = json.load(f)

# 检查 E383 在所有月份
print('=== E383 多月数据 ===')
for d in em:
    if d['employerId'] == 383:
        print(f"{d['month']}: emp={d['avgEmployees']}, wage={d['avgHourlyRate']:.2f}, jobs={d['jobCount']}, pros={d['prosperityScore']:.4f}, health={d['healthScore']:.4f}")

# 检查所有企业的平均繁荣度
print()
print('=== 月度整体平均繁荣度 ===')
months = sorted(set(d['month'] for d in em))
for m in months:
    arr = [d for d in em if d['month'] == m]
    avg = sum(d['prosperityScore'] for d in arr) / len(arr)
    print(f'{m}: N={len(arr)}, avg prosperity={avg:.4f}')

# 检查不同企业的繁荣度
print()
print('=== 不同企业繁荣度样本 ===')
sample_ids = [383, 437, 877, 1786, 835]
for eid in sample_ids:
    arr = [d for d in em if d['employerId'] == eid]
    if arr:
        first = arr[0]
        last = arr[-1]
        print(f"E{eid}: first={first['prosperityScore']:.4f}, last={last['prosperityScore']:.4f}, change={last['prosperityScore']-first['prosperityScore']:.4f}")
