"""
MC3.md 数据/可视化支撑审计脚本
核验文档中所有具体数字是否能从数据文件或代码逻辑得到支撑
"""
import json
import statistics
from collections import defaultdict, Counter

# ===== 1. KPI 卡片 (图1) =====
print("=" * 60)
print("【KPI 卡片 / 图 1 验证】")
print("=" * 60)

with open(r'visualization\data\employers.json', 'r', encoding='utf-8') as f:
    employers = json.load(f)
with open(r'visualization\data\employer_monthly.json', 'r', encoding='utf-8') as f:
    em_monthly = json.load(f)
with open(r'visualization\data\resident_monthly.json', 'r', encoding='utf-8') as f:
    res_monthly = json.load(f)
with open(r'visualization\data\city_overview.json', 'r', encoding='utf-8') as f:
    city_overview = json.load(f)
with open(r'visualization\data\city_financial.json', 'r', encoding='utf-8') as f:
    city_financial = json.load(f)
with open(r'visualization\data\top_prosperity.json', 'r', encoding='utf-8') as f:
    top_prosperity = json.load(f)
with open(r'visualization\data\bottom_prosperity.json', 'r', encoding='utf-8') as f:
    bot_prosperity = json.load(f)
with open(r'visualization\data\resident_balance.json', 'r', encoding='utf-8') as f:
    balance = json.load(f)
with open(r'visualization\data\financial_status_dist.json', 'r', encoding='utf-8') as f:
    status_dist = json.load(f)
with open(r'visualization\data\resident_groups.json', 'r', encoding='utf-8') as f:
    res_groups = json.load(f)
with open(r'visualization\data\flow_edges.json', 'r', encoding='utf-8') as f:
    flow_edges = json.load(f)
with open(r'visualization\data\job_transitions.json', 'r', encoding='utf-8') as f:
    transitions = json.load(f)
with open(r'visualization\data\transition_summary.json', 'r', encoding='utf-8') as f:
    trans_summary = json.load(f)
with open(r'visualization\data\group_summary.json', 'r', encoding='utf-8') as f:
    group_summary = json.load(f)

# 总企业数 vs 活跃
print(f"总企业数 (employers.json): {len(employers)}")
print(f"活跃企业数 (em_monthly 出现): {len(set(d['employerId'] for d in em_monthly))}")

# 平均繁荣度 (从 em_monthly 聚合，按企业)
emp_pros = defaultdict(list)
for d in em_monthly:
    emp_pros[d['employerId']].append(d['prosperityScore'])
emp_avg_pros = {e: sum(p)/len(p) for e, p in emp_pros.items()}
print(f"平均繁荣度 (企业平均后, 全局): {sum(emp_avg_pros.values())/len(emp_avg_pros):.3f}")

# 平均健康度
emp_health = defaultdict(list)
for d in em_monthly:
    emp_health[d['employerId']].append(d['healthScore'])
emp_avg_health = {e: sum(p)/len(p) for e, p in emp_health.items()}
print(f"平均健康度 (企业平均后, 全局): {sum(emp_avg_health.values())/len(emp_avg_health):.3f}")

# 流动率 (13 月平均, 排除 2022-03)
months = sorted(set(d['month'] for d in em_monthly))
months_in_window = [m for m in months if m >= '2022-04' and m <= '2023-04']
emp_t = defaultdict(list)
for d in em_monthly:
    if d['month'] in months_in_window:
        emp_t[d['employerId']].append(d['turnoverRate'])
emp_avg_t = {e: sum(p)/len(p) for e, p in emp_t.items()}
print(f"13 月平均流动率 (排除 2022-03): {sum(emp_avg_t.values())/len(emp_avg_t)*100:.3f}%")

# 繁荣度增长
print(f"繁荣度增长 (0.1% 验证): {emp_avg_pros[top_prosperity[0]['employerId']]:.3f}")

print()

# ===== 2. 图 2 趋势 (overview-trend.png) =====
print("=" * 60)
print("【图 2 趋势验证】")
print("=" * 60)

# 2022-05 之后 繁荣度恒为 0.448
for m in ['2022-05', '2022-08', '2022-12', '2023-04']:
    vals = [d['prosperityScore'] for d in em_monthly if d['month'] == m]
    print(f"  {m} 月繁荣度: {sum(vals)/len(vals):.3f}")

# 2022-03 流动率 80%
march_t = [d['turnoverRate'] for d in em_monthly if d['month'] == '2022-03']
print(f"  2022-03 流动率均值: {sum(march_t)/len(march_t)*100:.3f}%")

print()

# ===== 3. 图 3 企业类型 =====
print("=" * 60)
print("【图 3 企业类型分布验证】")
print("=" * 60)
type_counts = Counter(e['businessType'] for e in employers)
total = len(employers)
for t, c in type_counts.most_common():
    print(f"  {t}: {c} ({c/total*100:.1f}%)")
print(f"  总计: {total}")
print()

# ===== 4. 图 4 Top 15 验证 =====
print("=" * 60)
print("【图 4 Top 15 验证】")
print("=" * 60)
print("E1786 (Top 1):", top_prosperity[0])
print("E383 (Top 2):", top_prosperity[1])
print("E437 (Top 3):", top_prosperity[2])
print("E877 (Top 4):", top_prosperity[3])
print("E1771 (Top 5):", top_prosperity[4])
print("E429 (Top 6):", top_prosperity[5])
# E1285 流动率 18% 验证
e1285_data = [d for d in em_monthly if d['employerId'] == 1285]
e1285_turn = sum(d['turnoverRate'] for d in e1285_data) / len(e1285_data) * 100
print(f"E1285 平均流动率: {e1285_turn:.1f}%")
print()

# ===== 5. 图 5 Bottom 15 验证 =====
print("=" * 60)
print("【图 5 Bottom 15 验证】")
print("=" * 60)
print("E835 (Bottom 1):", bot_prosperity[0])
print("E1791:", next((b for b in bot_prosperity if b['employerId'] == 1791), None))
print()

# ===== 6. 图 7 5 类企业箱线 =====
print("=" * 60)
print("【图 7 箱线验证】")
print("=" * 60)
emp_map = {e['employerId']: e for e in employers}
type_pros = defaultdict(list)
for eid, pros in emp_avg_pros.items():
    bt = emp_map.get(eid, {}).get('businessType', '一般企业')
    type_pros[bt].append(pros)
for bt, pros in sorted(type_pros.items()):
    pros_sorted = sorted(pros)
    n = len(pros_sorted)
    q1 = pros_sorted[n//4]
    median = pros_sorted[n//2]
    q3 = pros_sorted[3*n//4]
    print(f"  {bt:24s}: n={n}, Q1={q1:.3f}, 中位={median:.3f}, Q3={q3:.3f}")
print()

# ===== 7. 图 10/11 财务趋势 =====
print("=" * 60)
print("【图 10/11 城市财务验证】")
print("=" * 60)
print("city_overview keys:", list(city_overview.keys())[:5] if isinstance(city_overview, dict) else type(city_overview))
if isinstance(city_overview, list):
    sample = city_overview[0]
    print("  Sample:", sample)

# 从 resident_monthly 聚合
month_inc = defaultdict(list)
month_exp = defaultdict(list)
for d in res_monthly:
    month_inc[d['month']].append(d.get('income', d.get('wage', 0)))
    month_exp[d['month']].append(d.get('expense', 0))
print(f"  2022-03 月均收入: {sum(month_inc['2022-03'])/len(month_inc['2022-03']):.0f}")
print(f"  2022-04 月均收入: {sum(month_inc['2022-04'])/len(month_inc['2022-04']):.0f}")
print(f"  2023-04 月均收入: {sum(month_inc['2023-04'])/len(month_inc['2023-04']):.0f}")
print(f"  2022-03 月均支出: {sum(month_exp['2022-03'])/len(month_exp['2022-03']):.0f}")
print(f"  2022-04 月均支出: {sum(month_exp['2022-04'])/len(month_exp['2022-04']):.0f}")
print(f"  2023-04 月均支出: {sum(month_exp['2023-04'])/len(month_exp['2023-04']):.0f}")
print()

# ===== 8. 图 12 4 群体 =====
print("=" * 60)
print("【图 12 4 群体验证】")
print("=" * 60)
print("group_summary keys:", list(group_summary.keys()) if isinstance(group_summary, dict) else type(group_summary))
if isinstance(group_summary, list):
    for g in group_summary:
        print(f"  {g}")
elif isinstance(group_summary, dict):
    for k, v in group_summary.items():
        print(f"  {k}: {v}")
print()

# ===== 9. 图 14 账户余额 =====
print("=" * 60)
print("【图 14 账户余额验证】")
print("=" * 60)
print("balance keys:", list(balance.keys()) if isinstance(balance, dict) else type(balance))
if isinstance(balance, dict):
    for k in list(balance.keys())[:5]:
        v = balance[k]
        if isinstance(v, list):
            print(f"  {k}: 前 5 个 = {v[:5]}")
elif isinstance(balance, list):
    print(f"  Sample: {balance[0]}")
    print(f"  Total: {len(balance)}")
print()

# ===== 10. 图 15 财务状态 =====
print("=" * 60)
print("【图 15 Stable/Unstable 验证】")
print("=" * 60)
print("status_dist keys:", list(status_dist.keys()) if isinstance(status_dist, dict) else type(status_dist))
if isinstance(status_dist, dict):
    for k, v in list(status_dist.items())[:5]:
        print(f"  {k}: {v}")
print()

# ===== 11. 图 19 启动期时间分布 =====
print("=" * 60)
print("【图 19 启动期时间验证】")
print("=" * 60)
print("trans_summary keys:", list(trans_summary.keys()) if isinstance(trans_summary, dict) else type(trans_summary))
if isinstance(trans_summary, dict):
    for k in list(trans_summary.keys())[:10]:
        v = trans_summary[k]
        if isinstance(v, list):
            print(f"  {k}: n={len(v)}, sample={v[:3]}")
        else:
            print(f"  {k}: {v}")
elif isinstance(trans_summary, list):
    print(f"  Sample: {trans_summary[0]}")
print()

# ===== 12. 图 21 跳槽类型 =====
print("=" * 60)
print("【图 21 跳槽类型验证】")
print("=" * 60)
type_counter = Counter(t.get('type', t.get('transitionType', '?')) for t in transitions)
print(f"  跳槽类型: {dict(type_counter)}")
print(f"  总数: {len(transitions)}")
print()

# ===== 13. 图 20 健康度 Top 15 =====
print("=" * 60)
print("【图 20 健康度排名验证】")
print("=" * 60)
# 从 em_monthly 聚合
emp_h = {eid: sum(emp_health[eid])/len(emp_health[eid]) for eid in emp_health}
top_h = sorted(emp_h.items(), key=lambda x: -x[1])[:5]
print(f"  健康度 Top 5: {top_h}")
print()

# E1786 雷达
print("=" * 60)
print("【图 9 雷达 E1786 验证】")
print("=" * 60)
with open(r'visualization\data\employer_radar.json', 'r', encoding='utf-8') as f:
    radar = json.load(f)
print(f"  Radar type: {type(radar)}")
if isinstance(radar, dict):
    for k in list(radar.keys())[:5]:
        print(f"  {k}: {radar[k]}")
elif isinstance(radar, list):
    e1786 = next((r for r in radar if r.get('employerId') == 1786), None)
    print(f"  E1786 radar: {e1786}")
    e835 = next((r for r in radar if r.get('employerId') == 835), None)
    print(f"  E835 radar: {e835}")
