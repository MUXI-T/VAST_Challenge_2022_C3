#!/usr/bin/env python3
"""
Step 4: 计算就业流动
输入: participant_job_daily.csv, Jobs.csv, Employers.csv
输出: job_transition.csv, employer_flow_edges.csv
"""
import pandas as pd
import numpy as np
import os
import warnings
from path_config import ATTRIBUTES_DIR, OUTPUT_DIR, describe_paths
warnings.filterwarnings('ignore')

PATHS = describe_paths()
print(f"数据目录: {PATHS['datasets']}")
print(f"输出目录: {PATHS['output']}")

print("=== Step 4: 计算就业流动 ===")

# ============================================================
# 4.1 加载数据
# ============================================================
print("\n--- 4.1 加载数据 ---")
pjd = pd.read_csv(os.path.join(OUTPUT_DIR, 'participant_job_daily.csv'))
print(f"  participant_job_daily: {len(pjd):,} 行")

jobs = pd.read_csv(os.path.join(ATTRIBUTES_DIR, 'Jobs.csv'))
jobs['jobId'] = jobs['jobId'].astype(str)
print(f"  Jobs: {len(jobs)} 行")

employers = pd.read_csv(os.path.join(ATTRIBUTES_DIR, 'Employers.csv'))
import re
def parse_point(s):
    m = re.match(r'POINT\s*\(\s*(-?\d+\.?\d*)\s+(-?\d+\.?\d*)\s*\)', str(s))
    if m:
        return float(m.group(1)), float(m.group(2))
    return None, None
employers['x'], employers['y'] = zip(*employers['location'].apply(parse_point))
print(f"  Employers: {len(employers)} 行")

# ============================================================
# 4.2 按 participantId 排序，找相邻天 jobId 变化
# ============================================================
print("\n--- 4.2 计算跳槽 ---")
pjd = pjd.sort_values(['participantId', 'date']).reset_index(drop=True)
pjd['prev_jobId'] = pjd.groupby('participantId')['jobId'].shift(1)
pjd['prev_employerId'] = pjd.groupby('participantId')['employerId'].shift(1)

# 跳槽判断：前后两天 jobId 不同
pjd['is_transition'] = (pjd['jobId'] != pjd['prev_jobId']) & (pjd['prev_jobId'].notna())

transitions = pjd[pjd['is_transition']].copy()
print(f"  跳槽记录数: {len(transitions):,}")

# 构建 job_transition
job_transition = pd.DataFrame()
job_transition['participantId'] = transitions['participantId'].astype(int)
job_transition['date'] = transitions['date']
job_transition['fromJobId'] = transitions['prev_jobId']
job_transition['toJobId'] = transitions['jobId']
job_transition['fromEmployerId'] = transitions['prev_employerId']
job_transition['toEmployerId'] = transitions['employerId']

# 映射坐标
job_transition = job_transition.merge(
    employers[['employerId', 'x', 'y']].rename(columns={'x': 'fromX', 'y': 'fromY'}),
    left_on='fromEmployerId', right_on='employerId', how='left'
).drop(columns=['employerId'])

job_transition = job_transition.merge(
    employers[['employerId', 'x', 'y']].rename(columns={'x': 'toX', 'y': 'toY'}),
    left_on='toEmployerId', right_on='employerId', how='left'
).drop(columns=['employerId'])

# ============================================================
# 4.3 transitionType
# ============================================================
print("\n--- 4.3 跳槽类型分类 ---")
def classify_transition(row):
    from_job = str(row['fromJobId'])
    to_job = str(row['toJobId'])
    from_emp = row['fromEmployerId']
    to_emp = row['toEmployerId']

    if from_job == 'NA' and to_job != 'NA':
        return 'employment'
    elif from_job != 'NA' and to_job == 'NA':
        return 'unemployment'
    elif from_job != 'NA' and to_job != 'NA':
        if pd.notna(from_emp) and pd.notna(to_emp) and from_emp == to_emp:
            return 'same_employer'
        else:
            return 'job_change'
    return 'unknown'

job_transition['transitionType'] = job_transition.apply(classify_transition, axis=1)
print(f"  类型分布:\n{job_transition['transitionType'].value_counts()}")

job_transition.to_csv(os.path.join(OUTPUT_DIR, 'job_transition.csv'), index=False)
print(f"  ✅ job_transition.csv: {len(job_transition):,} 行")

# ============================================================
# 4.4 企业间流动边 employer_flow_edges
# ============================================================
print("\n--- 4.4 企业流动边 ---")
# 只取 job_change 类型（跨企业跳槽）
flow = job_transition[job_transition['transitionType'] == 'job_change'].copy()
flow['month'] = flow['date'].str[:7]  # YYYY-MM

# 按 month + fromEmployerId + toEmployerId 聚合
flow_edges = flow.groupby(['month', 'fromEmployerId', 'toEmployerId']).agg(
    count=('participantId', 'count'),
    fromX=('fromX', 'first'),
    fromY=('fromY', 'first'),
    toX=('toX', 'first'),
    toY=('toY', 'first')
).reset_index()

# 添加 pixel 坐标
import json
with open(os.path.join(OUTPUT_DIR, 'map_bounds.json'), encoding='utf-8') as f:
    mb = json.load(f)

def to_pixel_x(x):
    if pd.isna(x): return None
    return (x - mb['minX']) / (mb['maxX'] - mb['minX']) * mb['imageWidth']

def to_pixel_y(y):
    if pd.isna(y): return None
    return mb['imageHeight'] - (y - mb['minY']) / (mb['maxY'] - mb['minY']) * mb['imageHeight']

flow_edges['fromPixelX'] = flow_edges['fromX'].apply(to_pixel_x)
flow_edges['fromPixelY'] = flow_edges['fromY'].apply(to_pixel_y)
flow_edges['toPixelX'] = flow_edges['toX'].apply(to_pixel_x)
flow_edges['toPixelY'] = flow_edges['toY'].apply(to_pixel_y)

flow_edges.to_csv(os.path.join(OUTPUT_DIR, 'employer_flow_edges.csv'), index=False)
print(f"  ✅ employer_flow_edges.csv: {len(flow_edges):,} 行")
print(f"  月份范围: {flow_edges['month'].min()} ~ {flow_edges['month'].max()}")
print(f"  最大单边流量: {flow_edges['count'].max()}")

print("\n✅ Step 4 完成!")
