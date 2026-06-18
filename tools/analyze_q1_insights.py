import json

with open('visualization/data/top_prosperity.json','r',encoding='utf-8') as f:
    top = json.load(f)
with open('visualization/data/bottom_prosperity.json','r',encoding='utf-8') as f:
    bot = json.load(f)
with open('visualization/data/employers.json','r',encoding='utf-8') as f:
    emp = json.load(f)

# Top 5
print("=== Top 5 繁荣度 ===")
for i, t in enumerate(top[:5]):
    print(f"  {i+1}. E{t['employerId']} ({t['businessType']}): 繁荣度={t['avgProsperity']:.3f}, 员工={t['avgEmployees']:.1f}, 时薪=¥{t['avgHourlyRate']:.2f}")
t5_emp = sum(t['avgEmployees'] for t in top[:5])/5
t5_wage = sum(t['avgHourlyRate'] for t in top[:5])/5
print(f"  Top 5 平均: 员工={t5_emp:.1f}人, 时薪=¥{t5_wage:.2f}")

print(f"\n  Top 1 详细: 繁荣度={top[0]['avgProsperity']:.3f}, 员工={top[0]['avgEmployees']:.1f}, 时薪=¥{top[0]['avgHourlyRate']:.2f}")

# Bottom 5
print("\n=== Bottom 5 繁荣度 ===")
for i, b in enumerate(bot[:5]):
    print(f"  {i+1}. E{b['employerId']} ({b['businessType']}): 繁荣度={b['avgProsperity']:.3f}, 员工={b['avgEmployees']:.1f}, 时薪=¥{b['avgHourlyRate']:.2f}")
b5_emp = sum(b['avgEmployees'] for b in bot[:5])/5
b5_wage = sum(b['avgHourlyRate'] for b in bot[:5])/5
print(f"  Bottom 5 平均: 员工={b5_emp:.1f}人, 时薪=¥{b5_wage:.2f}")

print(f"\n  Bottom 1 详细: 繁荣度={bot[0]['avgProsperity']:.3f}, 员工={bot[0]['avgEmployees']:.1f}, 时薪=¥{bot[0]['avgHourlyRate']:.2f}")

# 最高 / 最低繁荣度
print(f"\n=== 全企业繁荣度范围 ===")
print(f"  最高: E{top[0]['employerId']} = {top[0]['avgProsperity']:.3f}")
print(f"  最低: E{bot[0]['employerId']} = {bot[0]['avgProsperity']:.3f}")
print(f"  差距: {top[0]['avgProsperity'] - bot[0]['avgProsperity']:.3f}")

# 类型分布
from collections import Counter
type_counts = Counter(e['businessType'] for e in emp)
print(f"\n=== 5 类企业分布 ===")
for t, c in type_counts.most_common():
    print(f"  {t}: {c} 家")
total = sum(type_counts.values())
print(f"  总计: {total}")
