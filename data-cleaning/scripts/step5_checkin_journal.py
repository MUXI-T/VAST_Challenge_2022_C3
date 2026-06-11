#!/usr/bin/env python3
"""
Step 5: 清洗 CheckinJournal.csv
输出: workplace_checkins.csv (合并到 employer_monthly 中)
"""
import pandas as pd
import numpy as np
import os
import warnings
from path_config import ATTRIBUTES_DIR, JOURNALS_DIR, OUTPUT_DIR, describe_paths
warnings.filterwarnings('ignore')

PATHS = describe_paths()
print(f"数据目录: {PATHS['datasets']}")
print(f"输出目录: {PATHS['output']}")

print("=== Step 5: 清洗 CheckinJournal.csv ===")

# ============================================================
# 5.1 读取
# ============================================================
print("\n--- 5.1 读取 ---")
cj_path = os.path.join(JOURNALS_DIR, 'CheckinJournal.csv')

# 用 chunksize 读
chunks = []
total = 0
for chunk in pd.read_csv(cj_path, chunksize=200000):
    total += len(chunk)
    chunks.append(chunk)
    print(f"  已读 {total:,} 行...", end='\r')

df = pd.concat(chunks, ignore_index=True)
print(f"\n  总行数: {len(df):,}")
print(f"  列: {list(df.columns)}")
print(f"  venueType 分布:\n{df['venueType'].value_counts()}")

# ============================================================
# 5.2 时间处理
# ============================================================
print("\n--- 5.2 时间处理 ---")
df['timestamp'] = pd.to_datetime(df['timestamp'])
df['month'] = df['timestamp'].dt.strftime('%Y-%m')
print(f"  月份范围: {df['month'].min()} ~ {df['month'].max()}")

# ============================================================
# 5.3 按 venueType 分类型聚合
# ============================================================
print("\n--- 5.3 聚合 ---")

# Workplace 签到（核心，用于 employer_monthly）
workplace = df[df['venueType'] == 'Workplace'].copy()
workplace_checkins = workplace.groupby(['venueId', 'month']).size().reset_index(name='workplaceCheckins')
workplace_checkins.columns = ['employerId', 'month', 'workplaceCheckins']
print(f"  workplaceCheckins: {len(workplace_checkins)} 行")

# 验证 venueId 与 employerId 的映射
wp_venues = set(workplace['venueId'].unique())
print(f"  唯一 Workplace venueId: {len(wp_venues)}")

# 检查与 Employers 的匹配
employers = pd.read_csv(os.path.join(ATTRIBUTES_DIR, 'Employers.csv'))
emp_ids = set(employers['employerId'].unique())
print(f"  唯一 employerId: {len(emp_ids)}")
print(f"  Workplace venueId ⊆ employerId: {wp_venues.issubset(emp_ids)}")
print(f"  差异 (venueId 不在 employerId 中): {wp_venues - emp_ids}")

# Restaurant 签到（备用）
restaurant = df[df['venueType'] == 'Restaurant'].copy()
restaurant_checkins = restaurant.groupby(['venueId', 'month']).size().reset_index(name='restaurantCheckins')

# Pub 签到（备用）
pub = df[df['venueType'] == 'Pub'].copy()
pub_checkins = pub.groupby(['venueId', 'month']).size().reset_index(name='pubCheckins')

# 保存全部
workplace_checkins.to_csv(os.path.join(OUTPUT_DIR, 'workplace_checkins.csv'), index=False)
restaurant_checkins.to_csv(os.path.join(OUTPUT_DIR, 'restaurant_checkins.csv'), index=False)
pub_checkins.to_csv(os.path.join(OUTPUT_DIR, 'pub_checkins.csv'), index=False)

print(f"  ✅ workplace_checkins.csv: {len(workplace_checkins)} 行")
print(f"  ✅ restaurant_checkins.csv: {len(restaurant_checkins)} 行 (备用)")
print(f"  ✅ pub_checkins.csv: {len(pub_checkins)} 行 (备用)")

print("\n✅ Step 5 完成!")
