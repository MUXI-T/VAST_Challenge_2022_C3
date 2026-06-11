import json
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]

with (PROJECT_ROOT / 'visualization' / 'data' / 'employer_monthly.json').open(encoding='utf-8') as f:
    em = json.load(f)

with (PROJECT_ROOT / 'visualization' / 'data' / 'resident_monthly.json').open(encoding='utf-8') as f:
    rm = json.load(f)

# 雇主月度数据变化
print('=== 雇主月度变化 ===')
months = sorted(set(d['month'] for d in em))
for m in months:
    arr = [d for d in em if d['month'] == m]
    total_emp = sum(d['avgEmployees'] for d in arr)
    total_jobs = sum(d['jobCount'] for d in arr)
    avg_turnover = sum(d['turnoverRate'] for d in arr) / len(arr)
    avg_pros = sum(d['prosperityScore'] for d in arr) / len(arr)
    print(f'{m}: N={len(arr)}, total_emp={total_emp:.0f}, total_jobs={total_jobs}, avg_turn={avg_turnover*100:.2f}%, avg_pros={avg_pros:.4f}')

# 居民月度数据
print()
print('=== 居民月度数据 ===')
months_r = sorted(set(d['month'] for d in rm))
for m in months_r:
    arr = [d for d in rm if d['month'] == m]
    if arr:
        avg_wage = sum(d.get('avgWage', 0) for d in arr) / len(arr)
        print(f'{m}: N={len(arr)}, avg_wage={avg_wage:.0f}')
