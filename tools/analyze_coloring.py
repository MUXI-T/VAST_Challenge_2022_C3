#!/usr/bin/env python3
"""分析 q1-quadrant.png 散点的着色逻辑与实际效果。"""
import json
from pathlib import Path
from collections import defaultdict, Counter

DATA = Path("c:/Users/LLL/Desktop/work5(1)/visualization/data")
em = json.load(open(DATA / "employer_monthly.json"))
employers = json.load(open(DATA / "employers.json"))

# 1. BIZTYPE_COLORS 颜色映射（来自 utils.js）
BIZTYPE_COLORS = {
    "一般企业": "#6b7290",        # 灰
    "大型稳定企业": "#4ade80",     # 绿
    "高薪高学历型企业": "#a78bfa",  # 紫
    "劳动力密集型企业": "#fbbf24",  # 黄
    "高风险企业": "#f87171",        # 红
}
COLOR_NAMES = {
    "#6b7290": "灰色",
    "#4ade80": "绿色",
    "#a78bfa": "紫色",
    "#fbbf24": "黄色",
    "#f87171": "红色",
}

# 2. 按企业聚合 + 关联 businessType
emp_map = {e["employerId"]: e for e in employers}
records = []
for e in employers:
    records.append({
        "id": e["employerId"],
        "type": e["businessType"],
        "color": BIZTYPE_COLORS.get(e["businessType"], "无")
    })

# 3. 各类型企业的数量
print("=" * 70)
print("【5 类企业数量分布】")
print("=" * 70)
type_count = Counter(r["type"] for r in records)
for t in BIZTYPE_COLORS:
    cnt = type_count.get(t, 0)
    color_name = COLOR_NAMES[BIZTYPE_COLORS[t]]
    print(f"  {t:<15} ({BIZTYPE_COLORS[t]}) {color_name:<4}: {cnt:>4} 家 ({cnt/len(records)*100:>5.1f}%)")
print(f"  合计: {len(records)} 家")

# 4. 检查是否有 businessType 不在 BIZTYPE_COLORS 中
print("\n【数据完整性检查】")
print("=" * 70)
unknown_types = set(r["type"] for r in records) - set(BIZTYPE_COLORS.keys())
print(f"未在颜色映射中的类型: {unknown_types if unknown_types else '无 ✓'}")

# 5. 检查每种类型在 4 象限中的分布（繁荣度中位 0.45，流动率中位 1.42%）
groups = defaultdict(lambda: {"prosSum": 0, "turnSum": 0, "count": 0})
for d in em:
    g = groups[d["employerId"]]
    g["prosSum"] += d["prosperityScore"]
    g["turnSum"] += d["turnoverRate"]
    g["count"] += 1

# 计算每家企业的 avgProsperity 和 avgTurnover
firm_data = {}
for eid, g in groups.items():
    firm_data[eid] = {
        "avgPros": g["prosSum"] / g["count"],
        "avgTurn": g["turnSum"] / g["count"],
        "type": emp_map.get(eid, {}).get("businessType", "一般企业"),
    }

# X 中位 = 0.4544, Y 中位 ≈ 0.0142
PROS_MED = 0.4544
TURN_MED = 0.0142

quadrants = {
    "左上 (低繁荣·高流动)": [],
    "右上 (高繁荣·高流动)": [],
    "左下 (低繁荣·低流动)": [],
    "右下 (高繁荣·低流动)": [],
}
for eid, fd in firm_data.items():
    if fd["avgPros"] < PROS_MED and fd["avgTurn"] > TURN_MED:
        q = "左上 (低繁荣·高流动)"
    elif fd["avgPros"] >= PROS_MED and fd["avgTurn"] > TURN_MED:
        q = "右上 (高繁荣·高流动)"
    elif fd["avgPros"] < PROS_MED and fd["avgTurn"] <= TURN_MED:
        q = "左下 (低繁荣·低流动)"
    else:
        q = "右下 (高繁荣·低流动)"
    quadrants[q].append(fd["type"])

print("\n【4 象限 × 5 类型的分布】")
print("=" * 70)
print(f"{'象限':<20} {'灰·一般':<10} {'绿·大型稳定':<12} {'紫·高薪高学历':<14} {'黄·劳密':<10} {'红·高风险':<10} {'合计':<6}")
for q, types in quadrants.items():
    cnt = Counter(types)
    print(f"{q:<20} {cnt.get('一般企业',0):<10} {cnt.get('大型稳定企业',0):<12} {cnt.get('高薪高学历型企业',0):<14} {cnt.get('劳动力密集型企业',0):<10} {cnt.get('高风险企业',0):<10} {sum(cnt.values()):<6}")

# 6. 关键诊断：红色点（高风险）都在哪里？
print("\n【高风险企业（红点）的位置分布】")
print("=" * 70)
print(f"{'企业':<8} {'繁荣度':<10} {'流动率%':<10} {'象限':<20}")
for fd_eid, fd in firm_data.items():
    if fd["type"] == "高风险企业":
        if fd["avgPros"] < PROS_MED and fd["avgTurn"] > TURN_MED:
            q = "左上"
        elif fd["avgPros"] >= PROS_MED and fd["avgTurn"] > TURN_MED:
            q = "右上"
        elif fd["avgPros"] < PROS_MED and fd["avgTurn"] <= TURN_MED:
            q = "左下"
        else:
            q = "右下"
        print(f"E{fd_eid:<7} {fd['avgPros']:<10.4f} {fd['avgTurn']*100:<10.2f} {q}")

# 7. 绿色点（大型稳定）应该都在哪里？
print("\n【大型稳定企业（绿点）的位置分布】")
print("=" * 70)
green_in_top_left = 0
green_in_bottom_right = 0
for fd_eid, fd in firm_data.items():
    if fd["type"] == "大型稳定企业":
        if fd["avgPros"] < PROS_MED and fd["avgTurn"] > TURN_MED:
            green_in_top_left += 1
        elif fd["avgPros"] >= PROS_MED and fd["avgTurn"] <= TURN_MED:
            green_in_bottom_right += 1
print(f"  绿点在 4 象限的分布: 左上={green_in_top_left} 右上=? 左下=? 右下={green_in_bottom_right}")

# 8. 计算颜色对比度
print("\n【视觉对比度问题】")
print("=" * 70)
print("5 种颜色在深色背景上的视觉效果：")
print("  灰色 #6b7290 - 暗灰，在深色背景上接近隐形")
print("  绿色 #4ade80 - 亮绿，醒目")
print("  紫色 #a78bfa - 亮紫，醒目")
print("  黄色 #fbbf24 - 亮黄，醒目")
print("  红色 #f87171 - 亮红，醒目")
print("⚠️ 一般企业（135 家，53.4%）使用灰色 #6b7290，**接近图表背景色 #0f1729**")
print("   这意味着 53.4% 的散点几乎不可见！")
