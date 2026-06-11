"""更精确分析繁荣度/健康度/流动率在所有月份的变化"""
import json
from collections import defaultdict
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATA_PATH = PROJECT_ROOT / "visualization" / "data" / "employer_monthly.json"

with DATA_PATH.open("r", encoding="utf-8") as f:
    em = json.load(f)

# 按月聚合
months = sorted(set(d['month'] for d in em))
print(f'月份: {len(months)}')
print()
print('每月整体平均（繁荣度/健康度/流动率）:')
print(f'{"month":<10} {"avg_pros":<10} {"avg_health":<10} {"avg_turn%":<10}')
prev = None
for m in months:
    arr = [d for d in em if d['month'] == m]
    avg_p = sum(d['prosperityScore'] for d in arr) / len(arr)
    avg_h = sum(d['healthScore'] for d in arr) / len(arr)
    avg_t = sum(d['turnoverRate'] for d in arr) / len(arr) * 100
    diff_p = (avg_p - prev[0]) * 1000 if prev else 0
    diff_h = (avg_h - prev[1]) * 1000 if prev else 0
    print(f'{m:<10} {avg_p:.6f}   {avg_h:.6f}   {avg_t:.2f}%   Δp={diff_p:+.3f}‰  Δh={diff_h:+.3f}‰')
    prev = (avg_p, avg_h, avg_t)

# 找到非 2022-03 的变化
print()
print('=== 2022-04 之后健康度的变化 (以 2022-04 为基准) ===')
base = sum(d['healthScore'] for d in em if d['month'] == '2022-04') / sum(1 for d in em if d['month'] == '2022-04')
print(f'基准 (2022-04): {base:.6f}')
for m in months:
    if m >= '2022-05':
        arr = [d for d in em if d['month'] == m]
        avg_h = sum(d['healthScore'] for d in arr) / len(arr)
        diff = (avg_h - base) * 1000
        print(f'{m}: {avg_h:.6f}  Δ = {diff:+.3f}‰')
