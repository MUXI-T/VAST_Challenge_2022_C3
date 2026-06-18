import json
import os
os.chdir('visualization')

with open('data/employer_monthly.json', 'r', encoding='utf-8') as f:
    em = json.load(f)
with open('data/employers.json', 'r', encoding='utf-8') as f:
    employers = json.load(f)
emp_map = {e['employerId']: e for e in employers}

# 按企业聚合
by_emp = {}
for d in em:
    if d['employerId'] not in by_emp:
        by_emp[d['employerId']] = {'health': 0, 'count': 0}
    by_emp[d['employerId']]['health'] += d['healthScore']
    by_emp[d['employerId']]['count'] += 1

arr = []
for eid, v in by_emp.items():
    emp = emp_map.get(eid)
    arr.append({
        'employerId': eid,
        'avgHealth': v['health'] / v['count'],
        'businessType': emp['businessType'] if emp else '一般企业'
    })

# 按类型分组
by_type = {}
for a in arr:
    by_type.setdefault(a['businessType'], []).append(a['avgHealth'])

# 5 类按预定义顺序
type_order = ["大型稳定企业", "高薪高学历型企业", "一般企业", "劳动力密集型企业", "高风险企业"]

print("各类型企业健康度统计:")
print(f"{'Type':<20} | {'N':<3} | {'Min':<6} | {'Q1':<6} | {'Med':<6} | {'Q3':<6} | {'Max':<6}")
for t in type_order:
    vals = sorted(by_type.get(t, []))
    n = len(vals)
    if n == 0:
        continue
    minv = vals[0]
    q1 = vals[n//4]
    med = vals[n//2]
    q3 = vals[3*n//4]
    maxv = vals[-1]
    avg = sum(vals)/n
    print(f"{t:<20} | {n:<3} | {minv:.3f} | {q1:.3f} | {med:.3f} | {q3:.3f} | {maxv:.3f}  (avg={avg:.3f})")

# 计算中位数差距
medians = {}
for t in type_order:
    vals = sorted(by_type.get(t, []))
    if vals:
        medians[t] = vals[len(vals)//2]
print()
print('中位数差距:')
print(f"  大型稳定 vs 高风险: {medians['大型稳定企业'] - medians['高风险企业']:.3f} = {(medians['大型稳定企业'] - medians['高风险企业'])*100:.1f}pp")
print(f"  大型稳定 vs 一般: {medians['大型稳定企业'] - medians['一般企业']:.3f} = {(medians['大型稳定企业'] - medians['一般企业'])*100:.1f}pp")
print(f"  大型稳定 vs 劳密: {medians['大型稳定企业'] - medians['劳动力密集型企业']:.3f} = {(medians['大型稳定企业'] - medians['劳动力密集型企业'])*100:.1f}pp")

# 总共多少家企业
print()
print(f"总企业数: {len(arr)}")
for t in type_order:
    print(f"  {t}: {len(by_type.get(t, []))}")
