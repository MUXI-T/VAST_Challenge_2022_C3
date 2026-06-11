#!/usr/bin/env python3
"""
Step 1: 清洗小表（静态数据）
输出: employer_profile.csv, employer_locations.csv, building_polygons.json, map_bounds.json
"""
import pandas as pd
import numpy as np
import json
import re
import os
from path_config import ATTRIBUTES_DIR, OUTPUT_DIR, describe_paths

PATHS = describe_paths()
print(f"数据目录: {PATHS['datasets']}")
print(f"输出目录: {PATHS['output']}")

# ============================================================
# 1.1 Employers.csv
# ============================================================
print("=== 1.1 Employers.csv ===")
employers = pd.read_csv(os.path.join(ATTRIBUTES_DIR, 'Employers.csv'))
print(f"  原始行数: {len(employers)}, 列: {list(employers.columns)}")

# 解析 POINT (x y)
def parse_point(s):
    m = re.match(r'POINT\s*\(\s*(-?\d+\.?\d*)\s+(-?\d+\.?\d*)\s*\)', str(s))
    if m:
        return float(m.group(1)), float(m.group(2))
    return None, None

employers['x'], employers['y'] = zip(*employers['location'].apply(parse_point))
print(f"  坐标解析完成, 样本: x={employers['x'].iloc[0]:.2f}, y={employers['y'].iloc[0]:.2f}")

# ============================================================
# 1.2 Jobs.csv
# ============================================================
print("\n=== 1.2 Jobs.csv ===")
jobs = pd.read_csv(os.path.join(ATTRIBUTES_DIR, 'Jobs.csv'))
print(f"  原始行数: {len(jobs)}, 列: {list(jobs.columns)}")

# 派生指标 per employerId
job_count = jobs.groupby('employerId').size().reset_index(name='jobCount')
avg_hourly = jobs.groupby('employerId')['hourlyRate'].mean().reset_index(name='avgHourlyRate')
# high education ratio: Bachelors or Graduate
jobs['isHighEdu'] = jobs['educationRequirement'].isin(['Bachelors', 'Graduate'])
high_edu = jobs.groupby('employerId')['isHighEdu'].mean().reset_index(name='highEduJobRatio')

# Merge into employer_profile
employer_profile = employers[['employerId', 'buildingId', 'x', 'y']].copy()
employer_profile = employer_profile.merge(job_count, on='employerId', how='left')
employer_profile = employer_profile.merge(avg_hourly, on='employerId', how='left')
employer_profile = employer_profile.merge(high_edu, on='employerId', how='left')

# Fill NaN for employers with no jobs
employer_profile['jobCount'] = employer_profile['jobCount'].fillna(0).astype(int)
employer_profile['avgHourlyRate'] = employer_profile['avgHourlyRate'].fillna(0)
employer_profile['highEduJobRatio'] = employer_profile['highEduJobRatio'].fillna(0)

print(f"  employer_profile 行数: {len(employer_profile)}")

# ============================================================
# 1.3 Buildings.csv
# ============================================================
print("\n=== 1.3 Buildings.csv ===")
buildings = pd.read_csv(os.path.join(ATTRIBUTES_DIR, 'Buildings.csv'))
print(f"  原始行数: {len(buildings)}, 列: {list(buildings.columns)}")

def parse_polygon(s):
    """解析 POLYGON ((x y, x y, ...)) 返回顶点数组和centroid"""
    s = str(s)
    # 找到最内层括号内容: (( ... ))
    start = s.find('((')
    end = s.rfind('))')
    if start == -1 or end == -1:
        return [], None, None, None, None, None, None
    inner = s[start+2:end]
    # 按逗号分割各坐标对
    pairs = inner.split(',')
    vertices = []
    xs, ys = [], []
    for p in pairs:
        p = p.strip().rstrip(')').strip()  # 去掉可能残留的括号
        parts = p.split()
        if len(parts) >= 2:
            try:
                x, y = float(parts[0]), float(parts[1])
                vertices.append([x, y])
                xs.append(x)
                ys.append(y)
            except ValueError:
                continue
    if not vertices:
        return [], None, None, None, None, None, None
    centroid_x = np.mean(xs)
    centroid_y = np.mean(ys)
    return vertices, centroid_x, centroid_y, min(xs), min(ys), max(xs), max(ys)

parsed = buildings['location'].apply(parse_polygon)
buildings['polygon_vertices'] = [p[0] for p in parsed]
buildings['centroidX'] = [p[1] for p in parsed]
buildings['centroidY'] = [p[2] for p in parsed]
buildings['minX'] = [p[3] for p in parsed]
buildings['minY'] = [p[4] for p in parsed]
buildings['maxX'] = [p[5] for p in parsed]
buildings['maxY'] = [p[6] for p in parsed]

# 输出 building_polygons.json
building_polygons = []
for _, row in buildings.iterrows():
    if row['polygon_vertices']:
        building_polygons.append({
            'buildingId': int(row['buildingId']),
            'buildingType': row['buildingType'],
            'polygon': row['polygon_vertices'],
            'centroidX': row['centroidX'],
            'centroidY': row['centroidY']
        })

with open(os.path.join(OUTPUT_DIR, 'building_polygons.json'), 'w', encoding='utf-8') as f:
    json.dump(building_polygons, f, ensure_ascii=False)
print(f"  building_polygons.json: {len(building_polygons)} 个建筑")

# ============================================================
# 1.4 map_bounds.json
# ============================================================
print("\n=== 1.4 map_bounds.json ===")
# 收集所有空间坐标
all_x = list(employers['x'].dropna()) + list(buildings['centroidX'].dropna())
all_y = list(employers['y'].dropna()) + list(buildings['centroidY'].dropna())

map_bounds = {
    'minX': min(all_x),
    'maxX': max(all_x),
    'minY': min(all_y),
    'maxY': max(all_y),
    'imageWidth': 1076,
    'imageHeight': 1144,
    'yAxisInverted': True
}
with open(os.path.join(OUTPUT_DIR, 'map_bounds.json'), 'w', encoding='utf-8') as f:
    json.dump(map_bounds, f, ensure_ascii=False)
print(f"  X范围: [{map_bounds['minX']:.1f}, {map_bounds['maxX']:.1f}]")
print(f"  Y范围: [{map_bounds['minY']:.1f}, {map_bounds['maxY']:.1f}]")

# ============================================================
# 1.5 employer_locations.csv (with pixel coords)
# ============================================================
print("\n=== 1.5 employer_locations.csv ===")
employer_locations = employers[['employerId', 'buildingId', 'x', 'y']].copy()

# 计算 pixel 坐标
def to_pixel_x(x):
    return (x - map_bounds['minX']) / (map_bounds['maxX'] - map_bounds['minX']) * map_bounds['imageWidth']

def to_pixel_y(y):
    return map_bounds['imageHeight'] - (y - map_bounds['minY']) / (map_bounds['maxY'] - map_bounds['minY']) * map_bounds['imageHeight']

employer_locations['pixelX'] = employer_locations['x'].apply(to_pixel_x)
employer_locations['pixelY'] = employer_locations['y'].apply(to_pixel_y)

# 关联 buildingType
employer_locations = employer_locations.merge(
    buildings[['buildingId', 'buildingType']], on='buildingId', how='left'
)

employer_locations.to_csv(os.path.join(OUTPUT_DIR, 'employer_locations.csv'), index=False)
print(f"  employer_locations.csv: {len(employer_locations)} 行")

# ============================================================
# 1.6 employer_profile.csv (without businessType yet - computed in step 6)
# ============================================================
print("\n=== 1.6 employer_profile.csv ===")
employer_profile.to_csv(os.path.join(OUTPUT_DIR, 'employer_profile.csv'), index=False)
print(f"  employer_profile.csv: {len(employer_profile)} 行")

# ============================================================
# 1.7 验证小表
# ============================================================
print("\n=== 1.7 验证小表（仅加载不处理） ===")
participants = pd.read_csv(os.path.join(ATTRIBUTES_DIR, 'Participants.csv'))
print(f"  Participants.csv: {len(participants)} 行, 列: {list(participants.columns)}")

schools = pd.read_csv(os.path.join(ATTRIBUTES_DIR, 'Schools.csv'))
print(f"  Schools.csv: {len(schools)} 行, 列: {list(schools.columns)}  ← 确认字段名")

apartments = pd.read_csv(os.path.join(ATTRIBUTES_DIR, 'Apartments.csv'))
print(f"  Apartments.csv: {len(apartments)} 行, 列: {list(apartments.columns)}")

restaurants = pd.read_csv(os.path.join(ATTRIBUTES_DIR, 'Restaurants.csv'))
print(f"  Restaurants.csv: {len(restaurants)} 行")

pubs = pd.read_csv(os.path.join(ATTRIBUTES_DIR, 'Pubs.csv'))
print(f"  Pubs.csv: {len(pubs)} 行")

print("\n✅ Step 1 完成!")
print(f"输出文件:")
for f in os.listdir(OUTPUT_DIR):
    fpath = os.path.join(OUTPUT_DIR, f)
    size = os.path.getsize(fpath)
    print(f"  {f} ({size:,} bytes)")
