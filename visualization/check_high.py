import json
with open('data/flow_edges.json', 'r', encoding='utf-8') as f:
    edges = json.load(f)

# count >= 2 边
high = [e for e in edges if e['count'] >= 2]
print(f'Edges with count >= 2: {len(high)}')
print(f'Total count in high edges: {sum(e["count"] for e in high)}')

# count >= 2 边 in 2022-03
high_mar = [e for e in high if e['month'] == '2022-03']
print(f'High edges in 2022-03: {len(high_mar)}')
print(f'Total count: {sum(e["count"] for e in high_mar)}')

# Doc says: 图上默认仅绘制 11 条 count ≥ 2 的高强度边（合计 24 人次）
