"""
MC3 可视化系统 - 数据预处理脚本
将清洗后的 CSV/JSON 数据转换为前端可用的 JSON 格式
"""
import json
import os
import pandas as pd
import numpy as np
from collections import defaultdict

# ==================== 路径配置 ====================
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(SCRIPT_DIR)
INPUT_DIR = os.path.join(PROJECT_ROOT, "data-cleaning", "output")
OUTPUT_DIR = os.path.join(SCRIPT_DIR, "data")

# ==================== 统一时间口径 ====================
RAW_COVERAGE_START = "2022-03"
RAW_COVERAGE_END = "2023-05"
DISPLAY_WINDOW_START = "2022-03"
DISPLAY_WINDOW_END = "2023-04"
FULL_ANALYSIS_START = "2022-04"
FULL_ANALYSIS_END = "2023-04"
INIT_OBSERVATION_MONTH = "2022-03"
EXCLUDED_TAIL_MONTHS = ["2023-05"]

APP_ALIGNED_MAP_BOUNDS = {
    "minX": -4713.60847690511,
    "maxX": 2630.0,
    "minY": 32.60989190485245,
    "maxY": 7836.545593061912,
    "imageWidth": 1076,
    "imageHeight": 1144,
    "yAxisInverted": True,
    "derivation": {
        "source": "app-aligned full-image projection",
        "note": "Project raw x/y directly onto the full BaseMap.png extent without inner-content offsets."
    }
}

os.makedirs(OUTPUT_DIR, exist_ok=True)


def to_json(obj, path):
    """写出 JSON 文件，处理 NaN/NaT"""
    def clean(v):
        if isinstance(v, dict):
            return {k: clean(val) for k, val in v.items()}
        if isinstance(v, (list, tuple)):
            return [clean(x) for x in v]
        if v is None:
            return None
        if isinstance(v, float) and (np.isnan(v) or np.isinf(v)):
            return None
        return v

    with open(path, "w", encoding="utf-8") as f:
        json.dump(clean(obj), f, ensure_ascii=False, separators=(",", ":"))
    print(f"  -> {os.path.relpath(path, PROJECT_ROOT)} ({os.path.getsize(path)/1024:.1f} KB)")


def filter_month_range(df, month_col, start, end):
    """按 YYYY-MM 范围过滤月份。"""
    return df[(df[month_col] >= start) & (df[month_col] <= end)].copy()


def data_to_pixel(x, y, b=APP_ALIGNED_MAP_BOUNDS):
    if pd.isna(x) or pd.isna(y):
        return None, None

    px = (x - b["minX"]) / (b["maxX"] - b["minX"]) * b["imageWidth"]
    if b.get("yAxisInverted", True):
        py = (b["maxY"] - y) / (b["maxY"] - b["minY"]) * b["imageHeight"]
    else:
        py = (y - b["minY"]) / (b["maxY"] - b["minY"]) * b["imageHeight"]
    return float(px), float(py)


# ==================== 1. 企业元数据（包含位置+静态画像） ====================
print("[1/8] 合并企业元数据...")
profile = pd.read_csv(os.path.join(INPUT_DIR, "employer_profile.csv"))
locations = pd.read_csv(os.path.join(INPUT_DIR, "employer_locations.csv"))
employers = profile.merge(
    locations[["employerId", "buildingType"]],
    on="employerId",
    how="left"
)
employers[["pixelX", "pixelY"]] = employers.apply(
    lambda row: pd.Series(data_to_pixel(row["x"], row["y"])),
    axis=1
)
employers = employers.replace({np.nan: None})
employers_list = employers.to_dict(orient="records")
to_json(employers_list, os.path.join(OUTPUT_DIR, "employers.json"))


# ==================== 2. 企业月度数据 ====================
print("[2/8] 处理企业月度数据...")
em = pd.read_csv(os.path.join(INPUT_DIR, "employer_monthly.csv"))
if {"x", "y"}.issubset(em.columns):
    em[["pixelX", "pixelY"]] = em.apply(
        lambda row: pd.Series(data_to_pixel(row["x"], row["y"])),
        axis=1
    )
em = em.replace({np.nan: None})
# 前端展示窗口：保留初始化观察月 2022-03，但剔除不完整的 2023-05
em_display = filter_month_range(em, "month", DISPLAY_WINDOW_START, DISPLAY_WINDOW_END)
em_display_records = em_display.to_dict(orient="records")
to_json(em_display_records, os.path.join(OUTPUT_DIR, "employer_monthly.json"))

# 企业月度指标的列元信息
em_columns_meta = {
    "fields": list(em.columns),
    "months": sorted(em_display["month"].unique().tolist()),
    "employerCount": int(em_display["employerId"].nunique()),
    "monthCount": int(em_display["month"].nunique()),
    "employerCountTotal": int(employers["employerId"].nunique()),
    "employerCountActive": int(em_display["employerId"].nunique()),
    "residentCount": None,
    "rawCoverage": {
        "start": RAW_COVERAGE_START,
        "end": RAW_COVERAGE_END,
        "monthCount": 15,
    },
    "displayWindow": {
        "start": DISPLAY_WINDOW_START,
        "end": DISPLAY_WINDOW_END,
        "monthCount": int(em_display["month"].nunique()),
    },
    "fullAnalysisWindow": {
        "start": FULL_ANALYSIS_START,
        "end": FULL_ANALYSIS_END,
        "monthCount": 13,
    },
    "initObservationMonth": INIT_OBSERVATION_MONTH,
    "excludedTailMonths": EXCLUDED_TAIL_MONTHS,
}


# ==================== 3. 企业雷达指标 ====================
print("[3/8] 处理企业雷达指标...")
radar = pd.read_csv(os.path.join(INPUT_DIR, "employer_radar_metrics.csv"))
radar = radar.replace({np.nan: None})
radar_main = filter_month_range(radar, "month", DISPLAY_WINDOW_START, DISPLAY_WINDOW_END)
# 按 employerId + month 排序，确保前端取 .slice(-3) 时是最近三个月
radar_main = radar_main.sort_values(["employerId", "month"])
to_json(radar_main.to_dict(orient="records"), os.path.join(OUTPUT_DIR, "employer_radar.json"))


# ==================== 4. 居民月度财务 ====================
print("[4/8] 处理居民财务数据...")
rm = pd.read_csv(os.path.join(INPUT_DIR, "resident_monthly.csv"))
rm = rm.replace({np.nan: None})
rm_display = filter_month_range(rm, "month", DISPLAY_WINDOW_START, DISPLAY_WINDOW_END)

# 写回居民数量到统一元信息
em_columns_meta["residentCount"] = int(rm["participantId"].nunique())
to_json(em_columns_meta, os.path.join(OUTPUT_DIR, "employer_monthly_meta.json"))

# 按月聚合全城数据
city_monthly = rm_display.groupby("month").agg(
    avgWage=("wage", "mean"),
    avgFoodCost=("foodCost", "mean"),
    avgRecreationCost=("recreationCost", "mean"),
    avgShelterCost=("shelterCost", "mean"),
    avgEducationCost=("educationCost", "mean"),
    avgTotalCost=("totalCost", "mean"),
    avgNetBalance=("netBalance", "mean"),
    medianWage=("wage", "median"),
    medianTotalCost=("totalCost", "median"),
    medianNetBalance=("netBalance", "median"),
    participants=("participantId", "count"),
).reset_index().sort_values("month")

# 计算中位数/均值 比（生活质量指数）
city_monthly["costIncomeRatio"] = city_monthly["avgTotalCost"] / city_monthly["avgWage"]
city_monthly["savingsRate"] = city_monthly["avgNetBalance"] / city_monthly["avgWage"]

to_json(city_monthly.to_dict(orient="records"), os.path.join(OUTPUT_DIR, "city_financial.json"))

# 居民个体（精简版：仅保留关键字段）
rm_slim = rm_display[["month", "participantId", "wage", "totalCost", "netBalance",
                      "foodCost", "recreationCost", "shelterCost", "educationCost"]]
to_json(rm_slim.to_dict(orient="records"), os.path.join(OUTPUT_DIR, "resident_monthly.json"))


# ==================== 5. 居民群体月度财务 ====================
print("[5/8] 处理居民群体对比数据...")
rgm = pd.read_csv(os.path.join(INPUT_DIR, "resident_group_monthly.csv"))
rgm = rgm.replace({np.nan: None})
rgm_display = filter_month_range(rgm, "month", DISPLAY_WINDOW_START, DISPLAY_WINDOW_END)
# 衍生指标
rgm_display["costIncomeRatio"] = rgm_display["avgCost"] / rgm_display["avgWage"]
rgm_display["savingsRate"] = rgm_display["avgNetBalance"] / rgm_display["avgWage"]
to_json(rgm_display.to_dict(orient="records"), os.path.join(OUTPUT_DIR, "resident_groups.json"))


# ==================== 6. 居民账户余额与状态 ====================
print("[6/8] 处理居民余额数据...")
rbm = pd.read_csv(os.path.join(INPUT_DIR, "resident_balance_monthly.csv"))
rbm = rbm.replace({np.nan: None})
rbm_display = filter_month_range(rbm, "month", DISPLAY_WINDOW_START, DISPLAY_WINDOW_END)

# 全城月均余额
city_balance = rbm_display.groupby("month").agg(
    avgBalance=("avgAvailableBalance", "mean"),
    medianBalance=("avgAvailableBalance", "median"),
    unstableRatio=("unstableRatio", "mean"),
    participants=("participantId", "count"),
).reset_index().sort_values("month")
# 财务状态计数
status_counts = rbm_display.groupby(["month", "financialStatusMode"]).size().unstack(fill_value=0)
status_pct = status_counts.div(status_counts.sum(axis=1), axis=0).reset_index()
city_balance_records = city_balance.to_dict(orient="records")
to_json(city_balance_records, os.path.join(OUTPUT_DIR, "city_balance.json"))
to_json(status_pct.to_dict(orient="records"), os.path.join(OUTPUT_DIR, "financial_status_dist.json"))

# 个人余额精简
rbm_slim = rbm_display[["month", "participantId", "avgAvailableBalance",
                        "financialStatusMode", "unstableRatio"]]
to_json(rbm_slim.to_dict(orient="records"), os.path.join(OUTPUT_DIR, "resident_balance.json"))


# ==================== 7. 跳槽记录 ====================
print("[7/8] 处理就业流动数据...")
jt = pd.read_csv(os.path.join(INPUT_DIR, "job_transition.csv"))
jt = jt.replace({np.nan: None})
jt_records = jt.to_dict(orient="records")
to_json(jt_records, os.path.join(OUTPUT_DIR, "job_transitions.json"))

# 流动边（已经在 CSV 中）
efe = pd.read_csv(os.path.join(INPUT_DIR, "employer_flow_edges.csv"))
if {"fromX", "fromY"}.issubset(efe.columns):
    efe[["fromPixelX", "fromPixelY"]] = efe.apply(
        lambda row: pd.Series(data_to_pixel(row["fromX"], row["fromY"])),
        axis=1
    )
if {"toX", "toY"}.issubset(efe.columns):
    efe[["toPixelX", "toPixelY"]] = efe.apply(
        lambda row: pd.Series(data_to_pixel(row["toX"], row["toY"])),
        axis=1
    )
efe = efe.replace({np.nan: None})
# 仅保留展示窗口
efe_main = filter_month_range(efe, "month", DISPLAY_WINDOW_START, DISPLAY_WINDOW_END)
to_json(efe_main.to_dict(orient="records"), os.path.join(OUTPUT_DIR, "flow_edges.json"))


# ==================== 8. 建筑多边形 + 地图参数 ====================
print("[8/8] 处理空间数据...")
map_bounds = APP_ALIGNED_MAP_BOUNDS
to_json(map_bounds, os.path.join(OUTPUT_DIR, "map_bounds.json"))

with open(os.path.join(INPUT_DIR, "building_polygons.json"), "r", encoding="utf-8") as f:
    buildings = json.load(f)
# 简化为仅商业建筑（避免冗余），并把多边形映射到像素坐标
buildings_simplified = []
for b in buildings:
    pixel_polygon = [list(data_to_pixel(p[0], p[1])) for p in b["polygon"]]
    cpx, cpy = data_to_pixel(b["centroidX"], b["centroidY"])
    buildings_simplified.append({
        "buildingId": b["buildingId"],
        "buildingType": b["buildingType"],
        "pixelPolygon": pixel_polygon,
        "pixelCentroidX": cpx,
        "pixelCentroidY": cpy,
    })
# 抽样：商业建筑用于底图（避免 JSON 过大）
commercial_buildings = [b for b in buildings_simplified if b["buildingType"] == "Commercial"]
# 全部商业建筑约 130 个左右
to_json(commercial_buildings, os.path.join(OUTPUT_DIR, "commercial_buildings.json"))


# ==================== 9. 衍生分析结果（用于解答.md） ====================
print("\n[*] 计算衍生分析结果...")

# 9.1 繁荣度 Top / Bottom
print("  - 繁荣度排名")
prosperity_by_employer = em_display.groupby("employerId").agg(
    avgProsperity=("prosperityScore", "mean"),
    avgHealth=("healthScore", "mean"),
    avgEmployees=("avgEmployees", "mean"),
    avgTurnover=("turnoverRate", "mean"),
    avgHourlyRate=("avgHourlyRate", "first"),
).reset_index()

prosperity_by_employer = prosperity_by_employer.merge(
    profile[["employerId", "businessType"]], on="employerId", how="left"
)
top10_prosperity = prosperity_by_employer.sort_values("avgProsperity", ascending=False).head(10)
bottom10_prosperity = prosperity_by_employer.sort_values("avgProsperity", ascending=True).head(10)
to_json(top10_prosperity.to_dict(orient="records"), os.path.join(OUTPUT_DIR, "top_prosperity.json"))
to_json(bottom10_prosperity.to_dict(orient="records"), os.path.join(OUTPUT_DIR, "bottom_prosperity.json"))

# 9.2 群体分析对比
print("  - 群体对比")
rgm_main = filter_month_range(rgm_display, "month", FULL_ANALYSIS_START, FULL_ANALYSIS_END)
group_summary = rgm_main.groupby("group").agg(
    avgWage=("avgWage", "mean"),
    avgCost=("avgCost", "mean"),
    avgNetBalance=("avgNetBalance", "mean"),
    avgFood=("avgFoodCost", "mean"),
    avgRecreation=("avgRecreationCost", "mean"),
    avgShelter=("avgShelterCost", "mean"),
    avgEducation=("avgEducationCost", "mean"),
    avgCostIncomeRatio=("costIncomeRatio", "mean"),
    avgSavingsRate=("savingsRate", "mean"),
).reset_index()
to_json(group_summary.to_dict(orient="records"), os.path.join(OUTPUT_DIR, "group_summary.json"))

# 9.3 就业流动统计
print("  - 就业流动统计")
transition_summary = {
    "totalTransitions": int(len(jt)),
    "byType": jt["transitionType"].value_counts().to_dict(),
    "byMonth": jt.groupby(jt["date"].str[:7]).size().to_dict(),
    "uniqueJobChangers": int(jt["participantId"].nunique()),
    "totalParticipants": int(rm["participantId"].nunique()),
    "avgTransitionsPerParticipant": round(len(jt) / rm["participantId"].nunique(), 4),
    "avgTransitionsPerJobChanger": round(len(jt) / max(jt["participantId"].nunique(), 1), 4),
    "participantsWithTransitionsRate": round(jt["participantId"].nunique() / rm["participantId"].nunique(), 4),
    "displayMonthCount": int(em_display["month"].nunique()),
    "fullAnalysisMonthCount": 13,
}
to_json(transition_summary, os.path.join(OUTPUT_DIR, "transition_summary.json"))

# 9.4 城市健康度总览
print("  - 城市健康度总览")
city_overview = {
    "avgProsperity": round(float(em_display["prosperityScore"].mean()), 3),
    "avgHealth": round(float(em_display["healthScore"].mean()), 3),
    "prosperityGrowth": round(
        float(em_display[em_display["month"] == FULL_ANALYSIS_END]["prosperityScore"].mean()) -
        float(em_display[em_display["month"] == FULL_ANALYSIS_START]["prosperityScore"].mean()), 3
    ),
    "avgTurnover": round(float(em_display["turnoverRate"].mean()), 3),
    "businessTypeCount": profile["businessType"].value_counts().to_dict(),
    "highRiskEmployerIds": profile[profile["businessType"] == "高风险企业"]["employerId"].astype(int).tolist(),
    "highWageEduEmployerIds": profile[profile["businessType"] == "高薪高学历型企业"]["employerId"].astype(int).tolist(),
    "stableEmployerIds": profile[profile["businessType"] == "大型稳定企业"]["employerId"].astype(int).tolist(),
    "laborIntensiveIds": profile[profile["businessType"] == "劳动力密集型企业"]["employerId"].astype(int).tolist(),
    "activeEmployerCount": int(em_display["employerId"].nunique()),
    "totalEmployerCount": int(employers["employerId"].nunique()),
}
to_json(city_overview, os.path.join(OUTPUT_DIR, "city_overview.json"))


# ==================== 10. 输出索引 ====================
print("\n[*] 写入数据索引...")
data_index = {
    "files": [
        "employers.json",
        "employer_monthly.json",
        "employer_monthly_meta.json",
        "employer_radar.json",
        "city_financial.json",
        "resident_monthly.json",
        "resident_groups.json",
        "city_balance.json",
        "financial_status_dist.json",
        "resident_balance.json",
        "job_transitions.json",
        "flow_edges.json",
        "map_bounds.json",
        "commercial_buildings.json",
        "top_prosperity.json",
        "bottom_prosperity.json",
        "group_summary.json",
        "transition_summary.json",
        "city_overview.json",
    ],
    "dataPath": "data/",
    "generated": pd.Timestamp.now().isoformat(),
}
to_json(data_index, os.path.join(OUTPUT_DIR, "index.json"))

print("\n[OK] 数据预处理完成！")
print(f"输出目录: {OUTPUT_DIR}")
