"""检查 flow_edges.json 中各月份的流动边数"""
import json
from collections import Counter
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
FLOW_PATH = PROJECT_ROOT / "visualization" / "data" / "flow_edges.json"

with FLOW_PATH.open("r", encoding="utf-8") as f:
    edges = json.load(f)

print(f'Total edges: {len(edges)}')
if edges:
    months = Counter(e['month'] for e in edges)
    for m in sorted(months):
        print(f'  {m}: {months[m]} edges')

# 检查是否有 2023-04
print()
print(f"是否有 2023-04 的边: {any(e['month'] == '2023-04' for e in edges)}")
