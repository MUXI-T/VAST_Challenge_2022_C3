import json
import statistics
from collections import defaultdict, Counter

with open(r'visualization\data\flow_edges.json', 'r', encoding='utf-8') as f:
    edges = json.load(f)

with open(r'visualization\data\employers.json', 'r', encoding='utf-8') as f:
    employers = json.load(f)

# employerId -> { businessType, pixelX, pixelY }
emp_map = {e['employerId']: e for e in employers}

# === 1. 边的月份分布 ===
print("=== 边的月份分布 ===")
month_counts = Counter()
for e in edges:
    month_counts[e['month']] += 1
for m, c in sorted(month_counts.items()):
    print(f"  {m}: {c} 条边")
print(f"  边总数: {len(edges)}")
print()

# === 2. 2022-03 月的边分析（默认展示月） ===
print("=== 2022-03 边分析 ===")
mar_edges = [e for e in edges if e['month'] == '2022-03']
print(f"总边数: {len(mar_edges)}")
print(f"count >= 2 的边: {len([e for e in mar_edges if e['count'] >= 2])}")
print(f"总人次: {sum(e['count'] for e in mar_edges)}")
print()

# === 3. 边的类型对分析（5x5） ===
print("=== 2022-03 类型对分析 ===")
type_pairs = defaultdict(lambda: {'count': 0, 'edges': 0})
for e in mar_edges:
    f = emp_map.get(e['fromEmployerId'])
    t = emp_map.get(e['toEmployerId'])
    if not f or not t:
        continue
    pair = (f['businessType'], t['businessType'])
    type_pairs[pair]['count'] += e['count']
    type_pairs[pair]['edges'] += 1

total_count = sum(v['count'] for v in type_pairs.values())
print(f"{'类型对':<40} 人次  占比   边数")
for (fb, tb), v in sorted(type_pairs.items(), key=lambda x: -x[1]['count']):
    print(f"  {fb:>10} -> {tb:<10}: {v['count']:>4} 人次 ({v['count']/total_count*100:>5.1f}%) {v['edges']:>3} 边")
print()

# === 4. 高强度路径（count >= 2）的空间分析 ===
print("=== 高强度路径（count >= 2）的空间分布 ===")
hi_edges = [e for e in mar_edges if e['count'] >= 2]
print(f"高强度路径数: {len(hi_edges)}, 总人次: {sum(e['count'] for e in hi_edges)}")

# 流动线起点和终点的位置
from_xs = [e['fromPixelX'] for e in hi_edges]
from_ys = [e['fromPixelY'] for e in hi_edges]
to_xs = [e['toPixelX'] for e in hi_edges]
to_ys = [e['toPixelY'] for e in hi_edges]
print(f"起点 X: min={min(from_xs):.0f}, max={max(from_xs):.0f}, mean={statistics.mean(from_xs):.0f}, median={statistics.median(from_xs):.0f}")
print(f"起点 Y: min={min(from_ys):.0f}, max={max(from_ys):.0f}, mean={statistics.mean(from_ys):.0f}, median={statistics.median(from_ys):.0f}")
print(f"终点 X: min={min(to_xs):.0f}, max={max(to_xs):.0f}, mean={statistics.mean(to_xs):.0f}, median={statistics.median(to_xs):.0f}")
print(f"终点 Y: min={min(to_ys):.0f}, max={max(to_ys):.0f}, mean={statistics.mean(to_ys):.0f}, median={statistics.median(to_ys):.0f}")
print()

# === 5. 流动距离分析 ===
print("=== 流动距离分析（高强度路径 count>=2）===")
import math
dists = []
for e in hi_edges:
    d = math.sqrt((e['fromPixelX'] - e['toPixelX'])**2 + (e['fromPixelY'] - e['toPixelY'])**2)
    dists.append(d)
print(f"距离: min={min(dists):.0f}px, max={max(dists):.0f}px, mean={statistics.mean(dists):.0f}px, median={statistics.median(dists):.0f}px")
print()

# === 6. 全部 12 条默认边详情 ===
print("=== 12 条默认展示边详情 ===")
top12 = sorted(mar_edges, key=lambda e: -e['count'])[:12]
for e in top12:
    f = emp_map.get(e['fromEmployerId'])
    t = emp_map.get(e['toEmployerId'])
    if not f or not t:
        continue
    print(f"  E{e['fromEmployerId']:>4}({f['businessType'][:4]}) -> E{e['toEmployerId']:>4}({t['businessType'][:4]}): {e['count']} 人次, 起点=({e['fromPixelX']:.0f}, {e['fromPixelY']:.0f}) 终点=({e['toPixelX']:.0f}, {e['toPixelY']:.0f})")
print()

# === 7. 流动线起点/终点的 4 区域分布 ===
print("=== 高强度路径的 4 区域分布（地图 1076x1144）===")
img_w, img_h = 1076, 1144
x_mid, y_mid = img_w/2, img_h/2
from_quads = Counter()
to_quads = Counter()
for e in hi_edges:
    fpx, fpy = e['fromPixelX'], e['fromPixelY']
    tpx, tpy = e['toPixelX'], e['toPixelY']
    if fpx < x_mid and fpy < y_mid: from_quads['左上(西北)'] += 1
    elif fpx >= x_mid and fpy < y_mid: from_quads['右上(东北)'] += 1
    elif fpx < x_mid and fpy >= y_mid: from_quads['左下(西南)'] += 1
    else: from_quads['右下(东南)'] += 1
    if tpx < x_mid and tpy < y_mid: to_quads['左上(西北)'] += 1
    elif tpx >= x_mid and tpy < y_mid: to_quads['右上(东北)'] += 1
    elif tpx < x_mid and tpy >= y_mid: to_quads['左下(西南)'] += 1
    else: to_quads['右下(东南)'] += 1

print("起点区域:", dict(from_quads))
print("终点区域:", dict(to_quads))
print()

# === 8. 高薪高学历型企业节点的连线数 ===
print("=== 各类型企业的连线统计（count>=2）===")
type_conn = defaultdict(lambda: {'out': 0, 'in': 0, 'out_count': 0, 'in_count': 0})
for e in hi_edges:
    f = emp_map.get(e['fromEmployerId'])
    t = emp_map.get(e['toEmployerId'])
    if not f or not t: continue
    type_conn[f['businessType']]['out'] += 1
    type_conn[f['businessType']]['out_count'] += e['count']
    type_conn[t['businessType']]['in'] += 1
    type_conn[t['businessType']]['in_count'] += e['count']

for bt, v in type_conn.items():
    print(f"  {bt:24s}: 出边 {v['out']:>2} 条 ({v['out_count']:>3} 人次), 入边 {v['in']:>2} 条 ({v['in_count']:>3} 人次)")
