#!/usr/bin/env python3
"""
Step 6-7: 计算企业月度指标 + 综合评分
输入: participant_job_daily, job_transition, employer_profile, workplace_checkins
输出: employer_monthly.csv, employer_radar_metrics.csv
      更新 employer_profile.csv (加入 businessType)
"""
import pandas as pd
import numpy as np
import os
import warnings
from path_config import OUTPUT_DIR, describe_paths
warnings.filterwarnings('ignore')

PATHS = describe_paths()
print(f"数据目录: {PATHS['datasets']}")
print(f"输出目录: {PATHS['output']}")

print("=== Step 6-7: 企业月度指标 + 综合评分 ===")

# ============================================================
# 6.1 加载所有输入数据
# ============================================================
print("\n--- 6.1 加载数据 ---")
pjd = pd.read_csv(os.path.join(OUTPUT_DIR, 'participant_job_daily.csv'))
pjd['date'] = pd.to_datetime(pjd['date'])
pjd['month'] = pjd['date'].dt.strftime('%Y-%m')
# 过滤：只保留有 employerId 的记录（有工作）
pjd_employed = pjd[pjd['employerId'].notna()].copy()
pjd_employed['employerId'] = pjd_employed['employerId'].astype(int)
print(f"  participant_job_daily: {len(pjd):,} 行, 有工作: {len(pjd_employed):,}")

transitions = pd.read_csv(os.path.join(OUTPUT_DIR, 'job_transition.csv'))
transitions['month'] = transitions['date'].str[:7]
print(f"  job_transition: {len(transitions):,} 行")

employer_profile = pd.read_csv(os.path.join(OUTPUT_DIR, 'employer_profile.csv'))
print(f"  employer_profile: {len(employer_profile):,} 行")

workplace_checkins = pd.read_csv(os.path.join(OUTPUT_DIR, 'workplace_checkins.csv'))
print(f"  workplace_checkins: {len(workplace_checkins):,} 行")

# ============================================================
# 6.2 计算 avgEmployees (日均员工数)
# ============================================================
print("\n--- 6.2 日均员工数 ---")
# 每天每个 employer 有多少唯一参与者
daily_emp = pjd_employed.groupby(['month', 'date', 'employerId'])['participantId'].nunique().reset_index(name='dailyEmployees')

# 每月平均（跨所有天）
avg_emp_monthly = daily_emp.groupby(['month', 'employerId'])['dailyEmployees'].mean().reset_index(name='avgEmployees')
avg_emp_monthly['avgEmployees'] = avg_emp_monthly['avgEmployees'].round(2)
print(f"  月度企业员工记录: {len(avg_emp_monthly)} 行")

# ============================================================
# 6.3 计算 inflow/outflow
# ============================================================
print("\n--- 6.3 流入流出 ---")
# 只计算 job_change 类型（跨企业跳槽）
job_change = transitions[transitions['transitionType'] == 'job_change'].copy()

inflow = job_change.groupby(['month', 'toEmployerId']).size().reset_index(name='inflow')
inflow.columns = ['month', 'employerId', 'inflow']

outflow = job_change.groupby(['month', 'fromEmployerId']).size().reset_index(name='outflow')
outflow.columns = ['month', 'employerId', 'outflow']

print(f"  inflow 记录: {len(inflow)} 行")
print(f"  outflow 记录: {len(outflow)} 行")

# ============================================================
# 6.4 合并所有指标 → employer_monthly
# ============================================================
print("\n--- 6.4 合并 ---")

# 以 avg_emp_monthly 为基础（所有有员工的 employer × month 组合）
employer_monthly = avg_emp_monthly.copy()

# 合并 inflow
employer_monthly = employer_monthly.merge(inflow, on=['month', 'employerId'], how='left')
employer_monthly['inflow'] = employer_monthly['inflow'].fillna(0).astype(int)

# 合并 outflow
employer_monthly = employer_monthly.merge(outflow, on=['month', 'employerId'], how='left')
employer_monthly['outflow'] = employer_monthly['outflow'].fillna(0).astype(int)

# 计算 netChange 和 turnoverRate
employer_monthly['netChange'] = employer_monthly['inflow'] - employer_monthly['outflow']
employer_monthly['turnoverRate'] = np.where(
    employer_monthly['avgEmployees'] > 0,
    (employer_monthly['inflow'] + employer_monthly['outflow']) / employer_monthly['avgEmployees'],
    0.0
)
employer_monthly['turnoverRate'] = employer_monthly['turnoverRate'].round(4)

# 合并静态指标
employer_monthly = employer_monthly.merge(
    employer_profile[['employerId', 'avgHourlyRate', 'jobCount', 'highEduJobRatio', 'x', 'y']],
    on='employerId', how='left'
)

# 合并 workplaceCheckins
employer_monthly = employer_monthly.merge(
    workplace_checkins, on=['employerId', 'month'], how='left'
)
employer_monthly['workplaceCheckins'] = employer_monthly['workplaceCheckins'].fillna(0).astype(int)

print(f"  employer_monthly: {len(employer_monthly)} 行")
print(f"  月份范围: {employer_monthly['month'].min()} ~ {employer_monthly['month'].max()}")
print(f"  企业数: {employer_monthly['employerId'].nunique()}")

# ============================================================
# 6.5 计算全局最大值（用于归一化）
# ============================================================
print("\n--- 6.5 全局归一化参数 ---")
# 使用跨所有月份的最大值
g_max_jobCount = employer_monthly['jobCount'].max()
g_max_avgEmployees = employer_monthly['avgEmployees'].max()
g_max_avgHourlyRate = employer_monthly['avgHourlyRate'].max()
g_max_turnoverRate = employer_monthly['turnoverRate'].max()
g_max_netChange = employer_monthly['netChange'].max()
g_max_workplaceCheckins = employer_monthly['workplaceCheckins'].max()

print(f"  max(jobCount)          = {g_max_jobCount}")
print(f"  max(avgEmployees)      = {g_max_avgEmployees:.2f}")
print(f"  max(avgHourlyRate)     = {g_max_avgHourlyRate:.2f}")
print(f"  max(turnoverRate)      = {g_max_turnoverRate:.4f}")
print(f"  max(netChange)         = {g_max_netChange}")
print(f"  max(workplaceCheckins) = {g_max_workplaceCheckins}")

# ============================================================
# 6.6 计算维度得分
# ============================================================
print("\n--- 6.6 维度得分 ---")

def safe_div(a, b):
    """安全除法"""
    if b == 0 or pd.isna(b):
        return 0.0
    return a / b

# 岗位规模得分
employer_monthly['jobScaleScore'] = employer_monthly['jobCount'].apply(
    lambda x: safe_div(x, g_max_jobCount))

# 员工规模得分
employer_monthly['employeeScaleScore'] = employer_monthly['avgEmployees'].apply(
    lambda x: safe_div(x, g_max_avgEmployees))

# 工资水平得分
employer_monthly['wageScore'] = employer_monthly['avgHourlyRate'].apply(
    lambda x: safe_div(x, g_max_avgHourlyRate))

# 岗位质量得分（已经是0~1）
employer_monthly['educationScore'] = employer_monthly['highEduJobRatio'].fillna(0)

# 员工增长得分（负值取0）
employer_monthly['growthScore'] = employer_monthly['netChange'].apply(
    lambda x: safe_div(max(x, 0), max(g_max_netChange, 1)))

# 稳定性得分（反向：turnoverRate 越高越不稳定）
employer_monthly['stabilityScore'] = employer_monthly['turnoverRate'].apply(
    lambda x: 1.0 - safe_div(x, max(g_max_turnoverRate, 0.0001)))

# 工作活跃度得分
employer_monthly['checkinScore'] = employer_monthly['workplaceCheckins'].apply(
    lambda x: safe_div(x, max(g_max_workplaceCheckins, 1)))

# ============================================================
# 6.7 计算综合评分
# ============================================================
print("\n--- 6.7 综合评分 ---")

# prosperityScore (问题1)
employer_monthly['prosperityScore'] = (
    0.20 * employer_monthly['jobScaleScore'] +
    0.20 * employer_monthly['employeeScaleScore'] +
    0.20 * employer_monthly['wageScore'] +
    0.15 * employer_monthly['educationScore'] +
    0.15 * employer_monthly['growthScore'] +
    0.10 * employer_monthly['stabilityScore']
)

# healthScore (问题3)
employer_monthly['healthScore'] = (
    0.25 * employer_monthly['employeeScaleScore'] +
    0.20 * employer_monthly['wageScore'] +
    0.20 * employer_monthly['growthScore'] +
    0.25 * employer_monthly['stabilityScore'] +
    0.10 * employer_monthly['checkinScore']
)

# 保留4位小数
for col in ['prosperityScore', 'healthScore']:
    employer_monthly[col] = employer_monthly[col].round(6)

print(f"  prosperityScore 范围: [{employer_monthly['prosperityScore'].min():.4f}, {employer_monthly['prosperityScore'].max():.4f}]")
print(f"  healthScore 范围: [{employer_monthly['healthScore'].min():.4f}, {employer_monthly['healthScore'].max():.4f}]")

# ============================================================
# 6.8 计算 businessType
# ============================================================
print("\n--- 6.8 企业类型 ---")
# 需要跨月聚合的指标来计算企业类型
emp_agg = employer_monthly.groupby('employerId').agg(
    avg_employees_mean=('avgEmployees', 'mean'),
    avg_hourly_rate=('avgHourlyRate', 'first'),
    job_count=('jobCount', 'first'),
    high_edu_ratio=('highEduJobRatio', 'first'),
    net_change_total=('netChange', 'sum'),
    turnover_rate_mean=('turnoverRate', 'mean')
).reset_index()

# 计算阈值
med_job = emp_agg['job_count'].median()
med_emp = emp_agg['avg_employees_mean'].median()
med_turnover = emp_agg['turnover_rate_mean'].median()
p75_wage = emp_agg['avg_hourly_rate'].quantile(0.75)
p50_wage = emp_agg['avg_hourly_rate'].quantile(0.50)
p25_wage = emp_agg['avg_hourly_rate'].quantile(0.25)
p25_job = emp_agg['job_count'].quantile(0.25)
p75_turnover = emp_agg['turnover_rate_mean'].quantile(0.75)

print(f"  jobCount中位数: {med_job}, avgEmployees中位数: {med_emp:.1f}")
print(f"  avgHourlyRate分位: 25%={p25_wage:.1f}, 50%={p50_wage:.1f}, 75%={p75_wage:.1f}")

def classify_business(row):
    """按优先级判定企业类型"""
    is_large = row['job_count'] >= med_job and row['avg_employees_mean'] >= med_emp
    is_stable = row['turnover_rate_mean'] <= med_turnover
    is_high_wage = row['avg_hourly_rate'] >= p75_wage
    is_high_edu = row['high_edu_ratio'] >= 0.5
    is_low_wage = row['avg_hourly_rate'] <= p50_wage
    is_low_edu = row['high_edu_ratio'] <= 0.2
    is_small = row['job_count'] <= p25_job
    is_high_risk = (row['avg_hourly_rate'] <= p25_wage and
                    row['net_change_total'] < 0 and
                    row['turnover_rate_mean'] >= p75_turnover)

    # 优先级判定
    if is_large and is_stable:
        return '大型稳定企业'
    elif is_high_risk:
        return '高风险企业'
    elif is_high_wage and is_high_edu:
        return '高薪高学历型企业'
    elif is_low_wage and is_low_edu and row['job_count'] >= med_job:
        return '劳动力密集型企业'
    elif is_small and is_high_wage and is_high_edu:
        return '小而精企业'
    else:
        return '一般企业'

emp_agg['businessType'] = emp_agg.apply(classify_business, axis=1)
print(f"  企业类型分布:\n{emp_agg['businessType'].value_counts()}")

# 更新 employer_profile.csv
employer_profile_updated = employer_profile.merge(
    emp_agg[['employerId', 'businessType']], on='employerId', how='left'
)
employer_profile_updated['businessType'] = employer_profile_updated['businessType'].fillna('一般企业')
employer_profile_updated.to_csv(os.path.join(OUTPUT_DIR, 'employer_profile.csv'), index=False)
print(f"  ✅ employer_profile.csv 已更新 (含 businessType)")

# ============================================================
# 6.9 保存 employer_monthly
# ============================================================
print("\n--- 6.9 保存 employer_monthly ---")
# 整理输出列
output_cols = [
    'month', 'employerId', 'avgEmployees', 'inflow', 'outflow', 'netChange',
    'turnoverRate', 'avgHourlyRate', 'jobCount', 'highEduJobRatio',
    'workplaceCheckins', 'healthScore', 'prosperityScore', 'x', 'y'
]
employer_monthly_output = employer_monthly[output_cols].copy()
employer_monthly_output.to_csv(os.path.join(OUTPUT_DIR, 'employer_monthly.csv'), index=False)
print(f"  ✅ employer_monthly.csv: {len(employer_monthly_output)} 行")

# ============================================================
# 6.10 计算雷达图指标
# ============================================================
print("\n--- 6.10 雷达图指标 ---")
radar = employer_monthly[['employerId', 'month', 'jobScaleScore', 'employeeScaleScore',
                           'wageScore', 'educationScore', 'growthScore', 'stabilityScore']].copy()
radar.to_csv(os.path.join(OUTPUT_DIR, 'employer_radar_metrics.csv'), index=False)
print(f"  ✅ employer_radar_metrics.csv: {len(radar)} 行")

# ============================================================
# 6.11 验证
# ============================================================
print("\n--- 6.11 验证 ---")
print(f"  总企业数: {employer_monthly['employerId'].nunique()}")
print(f"  总月份数: {employer_monthly['month'].nunique()}")
print(f"\n  prosperityScore TOP 5 企业:")
top5_prosperity = employer_monthly.groupby('employerId')['prosperityScore'].mean().sort_values(ascending=False).head(5)
print(top5_prosperity.to_string())

print(f"\n  healthScore BOTTOM 5 企业:")
bottom5_health = employer_monthly.groupby('employerId')['healthScore'].mean().sort_values().head(5)
print(bottom5_health.to_string())

print(f"\n✅ Step 6-7 完成!")
print(f"\n最终输出文件清单:")
for f in sorted(os.listdir(OUTPUT_DIR)):
    fpath = os.path.join(OUTPUT_DIR, f)
    size = os.path.getsize(fpath)
    print(f"  {f:40s} ({size:>12,} bytes)")
