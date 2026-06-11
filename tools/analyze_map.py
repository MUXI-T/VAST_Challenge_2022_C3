import json
import statistics
from collections import defaultdict

with open(r'visualization\data\employers.json', 'r', encoding='utf-8') as f:
    employers = json.load(f)

with open(r'visualization\data\employer_monthly.json', 'r', encoding='utf-8') as f:
    em_monthly = json.load(f)

with open(r'visualization\data\map_bounds.json', 'r', encoding='utf-8') as f:
    bounds = json.load(f)

# 地图像素范围
img_w = bounds['imageWidth']  # 1076
img_h = bounds['imageHeight']  # 1144
print(f"地图尺寸: {img_w} x {img_h} (像素)")
print()

# 计算每家企业的平均繁荣度
emp_pros = defaultdict(lambda: {'s': 0, 'c': 0, 'last': 0})
months = sorted(set(d['month'] for d in em_monthly))
last_month = months[-1]
for d in em_monthly:
    emp_pros[d['employerId']]['s'] += d['prosperityScore']
    emp_pros[d['employerId']]['c'] += 1
    if d['month'] == last_month:
        emp_pros[d['employerId']]['last'] = d['prosperityScore']

# 给每家企业加 prosper_avg 和 last_prosperity
for e in employers:
    eid = e['employerId']
    if emp_pros[eid]['c'] == 0:
        continue
    e['avgProsperity'] = emp_pros[eid]['s'] / emp_pros[eid]['c']
    e['lastProsperity'] = emp_pros[eid]['last']

# === 1. 地图 4 区域分布（按 1/2 中线划分） ===
print("=== 地图 4 区域企业数量（按像素坐标中线分）===")
x_mid = img_w / 2
y_mid = img_h / 2
quads = {
    '左上(西北)': 0, '右上(东北)': 0, '左下(西南)': 0, '右下(东南)': 0
}
for e in employers:
    px, py = e['pixelX'], e['pixelY']
    if px < x_mid and py < y_mid:
        quads['左上(西北)'] += 1
    elif px >= x_mid and py < y_mid:
        quads['右上(东北)'] += 1
    elif px < x_mid and py >= y_mid:
        quads['左下(西南)'] += 1
    else:
        quads['右下(东南)'] += 1
for k, v in quads.items():
    print(f"  {k}: {v} 家")
print(f"  总计: {sum(quads.values())} 家")
print()

# === 2. 5 类企业在地图上的中心位置 ===
print("=== 5 类企业的平均像素坐标（重心）===")
type_pts = defaultdict(list)
for e in employers:
    if 'avgProsperity' not in e:
        continue
    type_pts[e['businessType']].append((e['pixelX'], e['pixelY'], e['avgProsperity']))

for bt, pts in type_pts.items():
    avg_x = statistics.mean(p[0] for p in pts)
    avg_y = statistics.mean(p[1] for p in pts)
    avg_p = statistics.mean(p[2] for p in pts)
    # 距离地图中心 (img_w/2, img_h/2) 的距离
    dist_center = ((avg_x - x_mid) ** 2 + (avg_y - y_mid) ** 2) ** 0.5
    print(f"  {bt:24s}: 重心=({avg_x:.0f}, {avg_y:.0f}) 距中心={dist_center:.0f}px 平均繁荣度={avg_p:.3f} n={len(pts)}")
print()

# === 3. 繁荣度 3 档（绿/黄/红）的空间分布 ===
print("=== 繁荣度 3 档（地图颜色）分布 ===")
bins = {
    '绿色(≥0.55)': [],
    '黄色(0.4-0.55)': [],
    '红色(<0.4)': []
}
for e in employers:
    if 'lastProsperity' not in e:
        continue
    p = e['lastProsperity']
    if p >= 0.55:
        bins['绿色(≥0.55)'].append((e['pixelX'], e['pixelY']))
    elif p >= 0.4:
        bins['黄色(0.4-0.55)'].append((e['pixelX'], e['pixelY']))
    else:
        bins['红色(<0.4)'].append((e['pixelX'], e['pixelY']))

for k, pts in bins.items():
    if not pts:
        print(f"  {k}: 0 家")
        continue
    avg_x = statistics.mean(p[0] for p in pts)
    avg_y = statistics.mean(p[1] for p in pts)
    print(f"  {k}: {len(pts)} 家, 重心=({avg_x:.0f}, {avg_y:.0f})")
print()

# === 4. 高风险企业 10 家的具体位置 ===
print("=== 高风险企业 10 家的位置和类型 ===")
hr = [e for e in employers if e['businessType'] == '高风险企业']
for e in hr:
    if 'avgProsperity' not in e:
        continue
    print(f"  E{e['employerId']:>4}: pixel=({e['pixelX']:.0f}, {e['pixelY']:.0f}) 平均繁荣={e['avgProsperity']:.3f} 最新={e['lastProsperity']:.3f}")
print()

# === 5. 4 区域按 5 类企业的分布 ===
print("=== 4 区域 × 5 类型企业分布 ===")
matrix = defaultdict(lambda: defaultdict(int))
for e in employers:
    if 'avgProsperity' not in e:
        continue
    px, py = e['pixelX'], e['pixelY']
    if px < x_mid and py < y_mid:
        q = '左上(西北)'
    elif px >= x_mid and py < y_mid:
        q = '右上(东北)'
    elif px < x_mid and py >= y_mid:
        q = '左下(西南)'
    else:
        q = '右下(东南)'
    matrix[q][e['businessType']] += 1

biztypes = ['一般企业', '大型稳定企业', '高薪高学历型企业', '劳动力密集型企业', '高风险企业']
quads_order = ['左上(西北)', '右上(东北)', '左下(西南)', '右下(东南)']
print(f"{'区域':<14}" + ''.join(f"{bt[:6]:<12}" for bt in biztypes) + ' 合计')
for q in quads_order:
    row = f"{q:<14}"
    s = 0
    for bt in biztypes:
        c = matrix[q][bt]
        s += c
        row += f"{c:<12}"
    row += f"{s}"
    print(row)
print()

# === 6. 5 类企业的 x/y 坐标范围（验证集中区域） ===
print("=== 5 类企业像素坐标范围 ===")
for bt in biztypes:
    pts = type_pts.get(bt, [])
    if not pts:
        continue
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    print(f"  {bt:24s}: X={min(xs):.0f}~{max(xs):.0f} (中位 {statistics.median(xs):.0f}), Y={min(ys):.0f}~{max(ys):.0f} (中位 {statistics.median(ys):.0f})")
print()

# === 7. 整体空间分异：4 象限 平均繁荣度 ===
print("=== 4 区域平均繁荣度（验证空间分异）===")
region_pros = defaultdict(list)
for e in employers:
    if 'avgProsperity' not in e:
        continue
    px, py = e['pixelX'], e['pixelY']
    if px < x_mid and py < y_mid:
        q = '左上(西北)'
    elif px >= x_mid and py < y_mid:
        q = '右上(东北)'
    elif px < x_mid and py >= y_mid:
        q = '左下(西南)'
    else:
        q = '右下(东南)'
    region_pros[q].append(e['avgProsperity'])
for q in quads_order:
    if region_pros[q]:
        print(f"  {q}: 平均繁荣度={statistics.mean(region_pros[q]):.3f} n={len(region_pros[q])}")
