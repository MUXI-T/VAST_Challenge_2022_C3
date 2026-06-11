#!/usr/bin/env python3
"""分析 q1-quadrant.png 这张图：构造思路、数据分布、潜在问题。"""
import json
from pathlib import Path
from collections import defaultdict

DATA = Path("c:/Users/LLL/Desktop/work5(1)/visualization/data")
em = json.load(open(DATA / "employer_monthly.json"))
employers = json.load(open(DATA / "employers.json"))

# 1. 构造思路分析
print("=" * 70)
print("【构造思路】")
print("=" * 70)
print("""
散点图（scatter）：
- X 轴 = 繁荣度 avgProsperity（值域 0~1，图中量程 0.15~0.75）
- Y 轴 = 流动率 avgTurnover（百分比 0~30%）
- 散点大小 = √(员工数) × 6，最小 8px
- 散点颜色 = 5 类企业分类（绿/紫/黄/红/灰）
- 蓝色虚线 = 繁荣度中位 0.45 分隔线
- 4 个象限注释：
  * 💎 繁荣·高流动（左上）
  * ⭐ 繁荣·稳定（右上）
  * ⚠️ 衰退·高流动（左下）
  * 😐 衰退·稳定（右下）
""")

# 2. 数据按企业聚合
groups = defaultdict(lambda: {"prosperitySum": 0, "turnoverSum": 0, "empSum": 0, "count": 0, "wage": 0})
for d in em:
    g = groups[d["employerId"]]
    g["prosperitySum"] += d["prosperityScore"]
    g["turnoverSum"] += d["turnoverRate"]
    g["empSum"] += d["avgEmployees"]
    g["wage"] = d["avgHourlyRate"]
    g["count"] += 1

emp_map = {e["employerId"]: e for e in employers}
records = []
for eid, g in groups.items():
    rec = {
        "id": eid,
        "avgPros": round(g["prosperitySum"] / g["count"], 4),
        "avgTurn": round(g["turnoverSum"] / g["count"], 4),
        "avgEmp": round(g["empSum"] / g["count"], 2),
        "wage": g["wage"],
        "type": emp_map.get(eid, {}).get("businessType", "一般企业"),
    }
    records.append(rec)

# 3. 关键统计
print("=" * 70)
print("【Y 轴数据分布（流动率）】")
print("=" * 70)
turnover_pcts = [r["avgTurn"] * 100 for r in records]
print(f"最小值: {min(turnover_pcts):.4f}%")
print(f"最大值: {max(turnover_pcts):.4f}%")
print(f"中位数: {sorted(turnover_pcts)[len(turnover_pcts)//2]:.4f}%")
print(f"平均值: {sum(turnover_pcts)/len(turnover_pcts):.4f}%")
print(f"流动率 > 0 的企业: {sum(1 for t in turnover_pcts if t > 0)} / {len(records)}")
print(f"流动率 > 5% 的企业: {sum(1 for t in turnover_pcts if t > 5)}")
print(f"流动率 > 30%（Y 轴上限）: {sum(1 for t in turnover_pcts if t > 30)}")

print("\n【X 轴数据分布（繁荣度）】")
print("=" * 70)
prosp = [r["avgPros"] for r in records]
print(f"最小值: {min(prosp):.4f}")
print(f"最大值: {max(prosp):.4f}")
print(f"中位数: {sorted(prosp)[len(prosp)//2]:.4f}")
print(f"平均值: {sum(prosp)/len(prosp):.4f}")

# 4. 找出离群点
print("\n【离群点（流动率 Top 10）】")
print("=" * 70)
top10 = sorted(records, key=lambda r: -r["avgTurn"])[:10]
print(f"{'企业':<8} {'繁荣度':<10} {'流动率%':<10} {'员工':<6} {'类型':<15}")
for r in top10:
    print(f"E{r['id']:<7} {r['avgPros']:<10.4f} {r['avgTurn']*100:<10.2f} {r['avgEmp']:<6.2f} {r['type']}")

# 5. 象限分析
print("\n【4 象限分类】")
print("=" * 70)
pros_median = sorted(prosp)[len(prosp)//2]
print(f"繁荣度中位线: {pros_median:.4f}")
for q_name, q_logic in [
    ("💎 繁荣·高流动（低繁荣·高流动）", lambda r: r["avgPros"] < pros_median and r["avgTurn"] > 0.05),
    ("⭐ 繁荣·稳定（高繁荣·低流动）", lambda r: r["avgPros"] >= pros_median and r["avgTurn"] <= 0.05),
    ("⚠️ 衰退·高流动", lambda r: r["avgPros"] < pros_median and r["avgTurn"] > 0.05),
    ("😐 衰退·稳定", lambda r: r["avgPros"] < pros_median and r["avgTurn"] <= 0.05),
]:
    cnt = sum(1 for r in records if q_logic(r))
    print(f"  {q_name}: {cnt} 家")
