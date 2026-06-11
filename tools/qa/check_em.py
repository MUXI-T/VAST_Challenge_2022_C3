"""检查 emMonthly 中各月份的企业数"""
import json
from collections import Counter
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATA_PATH = PROJECT_ROOT / "visualization" / "data" / "employer_monthly.json"

with DATA_PATH.open("r", encoding="utf-8") as f:
    em = json.load(f)

print(f'Total: {len(em)}')
months = Counter(d['month'] for d in em)
for m in sorted(months):
    print(f'  {m}: {months[m]} enterprises')
