#!/usr/bin/env python3
"""
Step 2: 清洗 FinancialJournal.csv
输出: resident_monthly.csv, resident_group_monthly.csv
"""
import pandas as pd
import numpy as np
import os
import warnings
from path_config import JOURNALS_DIR, OUTPUT_DIR, describe_paths
warnings.filterwarnings('ignore')

PATHS = describe_paths()
print(f"数据目录: {PATHS['datasets']}")
print(f"输出目录: {PATHS['output']}")

print("=== Step 2: FinancialJournal 清洗 ===")

# ============================================================
# 2.1 读取 FinancialJournal
# ============================================================
print("\n--- 2.1 读取数据 ---")
fj_path = os.path.join(JOURNALS_DIR, 'FinancialJournal.csv')

# 用 chunksize 读大文件，同时收集数据
chunks = []
total_rows = 0
for chunk in pd.read_csv(fj_path, chunksize=200000):
    total_rows += len(chunk)
    chunks.append(chunk)
    print(f"  已读 {total_rows:,} 行...", end='\r')

df = pd.concat(chunks, ignore_index=True)
print(f"\n  总行数: {len(df):,}")
print(f"  列: {list(df.columns)}")
print(f"  category 分布:\n{df['category'].value_counts()}")

# ============================================================
# 2.2 去重
# ============================================================
print("\n--- 2.2 去重 ---")
before_dedup = len(df)
df = df.drop_duplicates()
after_dedup = len(df)
print(f"  去重前: {before_dedup:,}, 去重后: {after_dedup:,}, 删除: {before_dedup - after_dedup:,}")

# ============================================================
# 2.3 时间戳处理
# ============================================================
print("\n--- 2.3 时间戳处理 ---")
df['timestamp'] = pd.to_datetime(df['timestamp'])
df['month'] = df['timestamp'].dt.strftime('%Y-%m')
# 过滤主分析范围: 2022-03 ~ 2023-05（保留边界月份但标注）
df['is_full_month'] = df['month'].apply(
    lambda m: m >= '2022-04' and m <= '2023-04'
)
print(f"  月份范围: {df['month'].min()} ~ {df['month'].max()}")
print(f"  每月行数:\n{df.groupby('month').size().to_string()}")

# ============================================================
# 2.4 按 participantId + month 聚合
# ============================================================
print("\n--- 2.4 聚合 ---")
# 按category分别求和
pivot = df.pivot_table(
    values='amount',
    index=['participantId', 'month'],
    columns='category',
    aggfunc='sum',
    fill_value=0
).reset_index()

# 统一列名
pivot.columns.name = None
# 确保所有 category 列都存在
for cat in ['Wage', 'Food', 'Recreation', 'Shelter', 'Education', 'RentAdjustment']:
    if cat not in pivot.columns:
        pivot[cat] = 0.0

# 构建 resident_monthly
resident_monthly = pd.DataFrame()
resident_monthly['month'] = pivot['month']
resident_monthly['participantId'] = pivot['participantId'].astype(int)
resident_monthly['wage'] = pivot['Wage']
resident_monthly['foodCost'] = pivot['Food'].abs()
resident_monthly['recreationCost'] = pivot['Recreation'].abs()
resident_monthly['shelterCost'] = pivot['Shelter'].abs()
resident_monthly['educationCost'] = pivot['Education'].abs()
resident_monthly['rentAdjustment'] = pivot['RentAdjustment']
resident_monthly['totalCost'] = (resident_monthly['foodCost'] + resident_monthly['recreationCost'] +
                                  resident_monthly['shelterCost'] + resident_monthly['educationCost'])
resident_monthly['netBalance'] = (resident_monthly['wage'] + resident_monthly['rentAdjustment'] -
                                   resident_monthly['totalCost'])

print(f"  resident_monthly: {len(resident_monthly):,} 行")
print(f"  统计摘要:\n{resident_monthly.describe().to_string()}")

# 保存
resident_monthly.to_csv(os.path.join(OUTPUT_DIR, 'resident_monthly.csv'), index=False)
print(f"  ✅ resident_monthly.csv 已保存")

# ============================================================
# 2.5 合并 Participants → resident_group_monthly
# ============================================================
print("\n--- 2.5 群体分组 ---")
participants = pd.read_csv(os.path.join(PATHS['attributes'], 'Participants.csv'))

# 学历分组
participants['eduGroup'] = participants['educationLevel'].apply(
    lambda x: '低学历' if x in ['Low', 'HighSchoolOrCollege'] else '高学历'
)
# 是否有孩
participants['kidStatus'] = participants['haveKids'].apply(
    lambda x: '有孩' if x == True else '无孩'
)
# 交叉分组
participants['group'] = participants['eduGroup'] + participants['kidStatus']
print(f"  分组分布:\n{participants['group'].value_counts()}")

# 合并
rgm = resident_monthly.merge(
    participants[['participantId', 'group', 'educationLevel', 'haveKids', 'householdSize', 'age']],
    on='participantId', how='left'
)

# 按 group + month 聚合
group_monthly = rgm.groupby(['group', 'month']).agg(
    participantCount=('participantId', 'nunique'),
    avgWage=('wage', 'mean'),
    avgCost=('totalCost', 'mean'),
    avgNetBalance=('netBalance', 'mean'),
    avgFoodCost=('foodCost', 'mean'),
    avgRecreationCost=('recreationCost', 'mean'),
    avgShelterCost=('shelterCost', 'mean'),
    avgEducationCost=('educationCost', 'mean'),
    totalWage=('wage', 'sum'),
    totalCost=('totalCost', 'sum'),
    totalNetBalance=('netBalance', 'sum')
).reset_index()

# 保留2位小数
for col in group_monthly.columns:
    if group_monthly[col].dtype in ['float64', 'float32']:
        group_monthly[col] = group_monthly[col].round(2)

group_monthly.to_csv(os.path.join(OUTPUT_DIR, 'resident_group_monthly.csv'), index=False)
print(f"  resident_group_monthly: {len(group_monthly)} 行")
print(f"  ✅ resident_group_monthly.csv 已保存")

# ============================================================
# 2.6 验证
# ============================================================
print("\n--- 2.6 验证 ---")
print(f"  RentAdjustment 总行数: {(df['category'] == 'RentAdjustment').sum()}")
print(f"  RentAdjustment 涉及居民数: {df[df['category'] == 'RentAdjustment']['participantId'].nunique()}")
print(f"  月份数: {resident_monthly['month'].nunique()}")
print(f"  居民数: {resident_monthly['participantId'].nunique()}")

print("\n✅ Step 2 完成!")
