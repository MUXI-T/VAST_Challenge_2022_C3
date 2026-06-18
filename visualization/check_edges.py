import json
with open('data/flow_edges.json', 'r', encoding='utf-8') as f:
    edges = json.load(f)
with open('data/job_transitions.json', 'r', encoding='utf-8') as f:
    jt = json.load(f)

print(f'flow_edges.json: {len(edges)} 条边')
print(f'job_transitions.json: {len(jt)} 次跳槽')

# 按月统计 edges
month_edges = {}
for e in edges:
    m = e['month']
    month_edges[m] = month_edges.get(m, 0) + 1
print(f'Edges by month: {month_edges}')

# 按月统计 transitions
month_jt = {}
for d in jt:
    m = d['date'][:7]
    month_jt[m] = month_jt.get(m, 0) + 1
print(f'Transitions by month: {month_jt}')

# Doc says 268 条边，265 条（98.9%）在 2022-03
# 实际: edges by month 是什么？
print()
print('doc claims: 268 edges total, 265 (98.9%) in 2022-03, 3 in 2022-04')
print(f'Actual: {len(edges)} edges total')
# 268 = 265 + 3 ? Maybe not

# count by month
total_in_mar = sum(1 for e in edges if e['month'] == '2022-03')
total_in_apr = sum(1 for e in edges if e['month'] == '2022-04')
print(f'Edges in 2022-03: {total_in_mar}')
print(f'Edges in 2022-04: {total_in_apr}')

# transitions by month
mar_trans = sum(1 for d in jt if d['date'].startswith('2022-03'))
apr_trans = sum(1 for d in jt if d['date'].startswith('2022-04'))
print(f'Transitions in 2022-03: {mar_trans}')
print(f'Transitions in 2022-04: {apr_trans}')
print(f'  Mar / Total: {mar_trans/(mar_trans+apr_trans)*100:.2f}%')
