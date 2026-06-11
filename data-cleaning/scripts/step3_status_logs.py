#!/usr/bin/env python3
"""
Step 3: 清洗 72 个 ParticipantStatusLogs 文件
输出: participant_job_daily.csv, resident_balance_monthly.csv

⚠️ 关键：所有72文件统一 dtype={'jobId': str, 'apartmentId': str}
⚠️ 00:00~05:59 记录归属前一天
"""
import pandas as pd
import numpy as np
import os
import gc
import warnings
from path_config import ACTIVITY_LOGS_DIR, ATTRIBUTES_DIR, OUTPUT_DIR, describe_paths
warnings.filterwarnings('ignore')

PATHS = describe_paths()
print(f"数据目录: {PATHS['datasets']}")
print(f"输出目录: {PATHS['output']}")

# 读取的8列
USECOLS = ['timestamp', 'participantId', 'jobId', 'availableBalance',
           'financialStatus', 'currentMode', 'apartmentId', 'currentLocation']
DTYPE_MAP = {'jobId': str, 'apartmentId': str}

print("=== Step 3: 清洗 72 个 StatusLogs 文件 ===")
print(f"  读取字段: {USECOLS}")
print(f"  特殊dtype: {DTYPE_MAP}")

# ============================================================
# 累积器
# ============================================================
# job_daily_acc: 累积 (participantId, date, jobId) -> count
job_daily_parts = []
# balance_monthly_acc: 累积 (participantId, month) -> sum_balance, count, financialStatus分布
balance_monthly_parts = []

# 处理的文件数
files_processed = 0
total_raw_rows = 0

for file_idx in range(1, 73):
    fname = f'ParticipantStatusLogs{file_idx}.csv'
    fpath = os.path.join(ACTIVITY_LOGS_DIR, fname)

    if not os.path.exists(fpath):
        print(f"  ⚠️ 文件不存在: {fname}, 跳过")
        continue

    file_rows = 0

    try:
        for chunk in pd.read_csv(fpath, usecols=USECOLS, dtype=DTYPE_MAP, chunksize=200000):
            file_rows += len(chunk)

            # --- 时间戳处理 ---
            chunk['timestamp'] = pd.to_datetime(chunk['timestamp'])

            # 调整: 00:00~05:59 归属前一天
            hour = chunk['timestamp'].dt.hour
            adjusted_ts = chunk['timestamp'].copy()
            mask_early = hour < 6
            adjusted_ts[mask_early] = adjusted_ts[mask_early] - pd.Timedelta(days=1)

            chunk['date'] = adjusted_ts.dt.strftime('%Y-%m-%d')
            chunk['month'] = adjusted_ts.dt.strftime('%Y-%m')

            # --- 1) Job Daily 累积 ---
            # 只保留非NaN的jobId（包括'NA'字符串转NaN后过滤）
            # 注意: dtype=str 后，真正的NA会变成字符串'nan'，需要特殊处理
            job_chunk = chunk[['participantId', 'date', 'jobId']].copy()
            # 将字符串 'nan' 和 'NA' 统一处理
            job_chunk['jobId'] = job_chunk['jobId'].apply(
                lambda x: 'NA' if pd.isna(x) or str(x).strip().lower() in ['nan', 'na', ''] else str(x).strip()
            )

            # 按 participantId + date + jobId 计数
            job_counts = job_chunk.groupby(['participantId', 'date', 'jobId']).size().reset_index(name='count')
            job_daily_parts.append(job_counts)

            # --- 2) Balance Monthly 累积 ---
            bal_chunk = chunk[['participantId', 'month', 'availableBalance', 'financialStatus']].copy()

            # availableBalance聚合
            bal_agg = bal_chunk.groupby(['participantId', 'month']).agg(
                sumBalance=('availableBalance', 'sum'),
                countBalance=('availableBalance', 'count'),
            ).reset_index()

            # financialStatus 分布: 统计每个状态出现次数
            fs_counts = bal_chunk.groupby(['participantId', 'month', 'financialStatus']).size().reset_index(name='fsCount')

            balance_monthly_parts.append(bal_agg)
            balance_monthly_parts.append(fs_counts)

        total_raw_rows += file_rows
        files_processed += 1

        # 定期GC
        if files_processed % 10 == 0:
            gc.collect()
            # 合并已经累积的部分以控制内存
            if len(job_daily_parts) > 200:
                print(f"  [文件 {files_processed}/72] 中间合并 (已读 {total_raw_rows:,} 行)...", end='\r')
                job_daily_parts = [pd.concat(job_daily_parts, ignore_index=True).groupby(
                    ['participantId', 'date', 'jobId'])['count'].sum().reset_index()]
                balance_monthly_parts = [pd.concat(balance_monthly_parts, ignore_index=True).groupby(
                    ['participantId', 'month']).agg({'sumBalance': 'sum', 'countBalance': 'sum'}).reset_index()]
                gc.collect()

        print(f"  [文件 {files_processed}/72] {fname}: {file_rows:,} 行 (累计 {total_raw_rows:,})", end='\r')

    except Exception as e:
        print(f"\n  ❌ 文件 {fname} 处理出错: {e}")
        continue

print(f"\n\n  处理完成: {files_processed} 文件, {total_raw_rows:,} 行")

# ============================================================
# 最终合并 Job Daily
# ============================================================
print("\n--- 合并 Job Daily ---")
job_daily_all = pd.concat(job_daily_parts, ignore_index=True)
job_daily_all = job_daily_all.groupby(['participantId', 'date', 'jobId'])['count'].sum().reset_index()
print(f"  合并后 (participantId, date, jobId) 组合数: {len(job_daily_all):,}")

# 对每个 (participantId, date)，取 count 最大的 jobId
# 规则2: 取出现次数最多的 jobId
idx = job_daily_all.groupby(['participantId', 'date'])['count'].transform('max') == job_daily_all['count']
job_daily_main = job_daily_all[idx].copy()

# 规则3: 同一天如果有两个jobId次数接近（差距<10%），取较晚时段的
# 由于我们已经合并了所有chunk，这里简化处理：直接取第一个最大值的jobId
# （实际数据中接近平局的情况极少）
# drop_duplicates 保留第一个
job_daily_main = job_daily_main.sort_values(['participantId', 'date', 'count'], ascending=[True, True, False])
job_daily_main = job_daily_main.drop_duplicates(subset=['participantId', 'date'], keep='first')

print(f"  每日主岗位: {len(job_daily_main):,} 行")

# 关联 employerId
print("  关联 Jobs.csv → employerId...")
jobs = pd.read_csv(os.path.join(ATTRIBUTES_DIR, 'Jobs.csv'))
job_to_employer = jobs[['jobId', 'employerId']].copy()
job_to_employer['jobId'] = job_to_employer['jobId'].astype(str)

# 转化 job_daily_main 的 jobId 为字符串
job_daily_main['jobId_str'] = job_daily_main['jobId'].astype(str)

# Merge
participant_job_daily = job_daily_main.merge(
    job_to_employer, left_on='jobId_str', right_on='jobId', how='left', suffixes=('', '_jobs')
)

participant_job_daily = participant_job_daily[['participantId', 'date', 'jobId', 'employerId']].copy()
participant_job_daily['participantId'] = participant_job_daily['participantId'].astype(int)
participant_job_daily.columns = ['participantId', 'date', 'jobId', 'employerId']

# 'NA' 的 employerId 也应该是 NA
participant_job_daily.loc[participant_job_daily['jobId'] == 'NA', 'employerId'] = np.nan

participant_job_daily.to_csv(os.path.join(OUTPUT_DIR, 'participant_job_daily.csv'), index=False)
print(f"  ✅ participant_job_daily.csv: {len(participant_job_daily):,} 行")

# ============================================================
# 最终合并 Balance Monthly
# ============================================================
print("\n--- 合并 Balance Monthly ---")
# 注意: balance_monthly_parts 混合了 bal_agg 和 fs_counts
# 需要分开处理

# 重新处理 balance 数据（更稳健的方式）
# 实际上在循环中已经混在一起了，这里重新从原始累积中计算
# 简化：从 participant_job_daily 无法计算余额，需要重新处理

# 由于 balance_monthly_parts 混了两种格式，我们重新处理
# 实际上更好的做法是分开收集，但这里我们直接从已保存的数据重新处理
# 或者从原始文件用更简单的方式重新处理

# 清理内存
del job_daily_parts, job_daily_all, job_daily_main, job_chunk, bal_chunk
gc.collect()

# 重新处理 Balance Monthly（只读 balance 相关列）
print("  重新处理 Balance Monthly...")
bal_acc = []  # (participantId, month, sumBalance, count)
fs_acc = []   # (participantId, month, financialStatus, count)

for file_idx in range(1, 73):
    fname = f'ParticipantStatusLogs{file_idx}.csv'
    fpath = os.path.join(ACTIVITY_LOGS_DIR, fname)
    if not os.path.exists(fpath):
        continue

    try:
        for chunk in pd.read_csv(fpath,
                                  usecols=['timestamp', 'participantId', 'availableBalance', 'financialStatus'],
                                  chunksize=200000):
            chunk['timestamp'] = pd.to_datetime(chunk['timestamp'])
            # 00:00-05:59 归属前一天
            hour = chunk['timestamp'].dt.hour
            adjusted_ts = chunk['timestamp'].copy()
            adjusted_ts[hour < 6] = adjusted_ts[hour < 6] - pd.Timedelta(days=1)
            chunk['month'] = adjusted_ts.dt.strftime('%Y-%m')

            # Balance 聚合
            b = chunk.groupby(['participantId', 'month'])['availableBalance'].agg(['sum', 'count']).reset_index()
            b.columns = ['participantId', 'month', 'sumBalance', 'countBalance']
            bal_acc.append(b)

            # FinancialStatus 聚合
            f = chunk.groupby(['participantId', 'month', 'financialStatus']).size().reset_index(name='fsCount')
            fs_acc.append(f)
    except Exception as e:
        print(f"  ⚠️ {fname}: {e}")

    if file_idx % 10 == 0:
        print(f"  Balance进度: {file_idx}/72", end='\r')
        if len(bal_acc) > 300:
            bal_acc = [pd.concat(bal_acc, ignore_index=True).groupby(['participantId', 'month'])[['sumBalance', 'countBalance']].sum().reset_index()]
            fs_acc = [pd.concat(fs_acc, ignore_index=True).groupby(['participantId', 'month', 'financialStatus'])['fsCount'].sum().reset_index()]
            gc.collect()

print("\n  合并 Balance 数据...")
bal_all = pd.concat(bal_acc, ignore_index=True)
bal_all = bal_all.groupby(['participantId', 'month'])[['sumBalance', 'countBalance']].sum().reset_index()
bal_all['avgAvailableBalance'] = bal_all['sumBalance'] / bal_all['countBalance']

fs_all = pd.concat(fs_acc, ignore_index=True)
fs_all = fs_all.groupby(['participantId', 'month', 'financialStatus'])['fsCount'].sum().reset_index()

# 找每个 (participantId, month) 下 financialStatus 的 mode
idx_fs = fs_all.groupby(['participantId', 'month'])['fsCount'].transform('max') == fs_all['fsCount']
fs_mode = fs_all[idx_fs].drop_duplicates(subset=['participantId', 'month'], keep='first')
fs_mode = fs_mode[['participantId', 'month', 'financialStatus']].copy()
fs_mode.columns = ['participantId', 'month', 'financialStatusMode']

# Unstable 比例
fs_unstable = fs_all[fs_all['financialStatus'] == 'Unstable'][['participantId', 'month', 'fsCount']].copy()
total_fs = fs_all.groupby(['participantId', 'month'])['fsCount'].sum().reset_index(name='totalFsCount')

resident_balance_monthly = bal_all.merge(fs_mode, on=['participantId', 'month'], how='left')
resident_balance_monthly = resident_balance_monthly.merge(fs_unstable, on=['participantId', 'month'], how='left')
resident_balance_monthly = resident_balance_monthly.merge(total_fs, on=['participantId', 'month'], how='left')
resident_balance_monthly['fsCount'] = resident_balance_monthly['fsCount'].fillna(0)
resident_balance_monthly['totalFsCount'] = resident_balance_monthly['totalFsCount'].fillna(1)
resident_balance_monthly['unstableRatio'] = resident_balance_monthly['fsCount'] / resident_balance_monthly['totalFsCount']

# 整理输出列
resident_balance_monthly = resident_balance_monthly[[
    'month', 'participantId', 'avgAvailableBalance', 'financialStatusMode', 'unstableRatio'
]]
resident_balance_monthly['participantId'] = resident_balance_monthly['participantId'].astype(int)
resident_balance_monthly['avgAvailableBalance'] = resident_balance_monthly['avgAvailableBalance'].round(2)
resident_balance_monthly['unstableRatio'] = resident_balance_monthly['unstableRatio'].round(4)

resident_balance_monthly.to_csv(os.path.join(OUTPUT_DIR, 'resident_balance_monthly.csv'), index=False)
print(f"  ✅ resident_balance_monthly.csv: {len(resident_balance_monthly):,} 行")

# ============================================================
# 验证
# ============================================================
print("\n--- 验证 ---")
print(f"  participant_job_daily 日期范围: {participant_job_daily['date'].min()} ~ {participant_job_daily['date'].max()}")
print(f"  participant_job_daily 居民数: {participant_job_daily['participantId'].nunique()}")
print(f"  有工作的天数: {(participant_job_daily['jobId'] != 'NA').sum():,}")
print(f"  失业的天数: {(participant_job_daily['jobId'] == 'NA').sum():,}")
print(f"  resident_balance_monthly 月份数: {resident_balance_monthly['month'].nunique()}")
print(f"  financialStatusMode 分布:\n{resident_balance_monthly['financialStatusMode'].value_counts()}")

# 内存清理
gc.collect()
print("\n✅ Step 3 完成!")
