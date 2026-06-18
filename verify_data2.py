import json
from collections import Counter
import statistics

# Load all data
with open('visualization/data/city_financial.json', 'r', encoding='utf-8') as f:
    cf = json.load(f)
with open('visualization/data/financial_status_dist.json', 'r', encoding='utf-8') as f:
    fsd = json.load(f)
with open('visualization/data/city_balance.json', 'r', encoding='utf-8') as f:
    cb = json.load(f)
with open('visualization/data/employers.json', 'r', encoding='utf-8') as f:
    emp = json.load(f)
with open('visualization/data/top_prosperity.json', 'r', encoding='utf-8') as f:
    tp = json.load(f)
with open('visualization/data/bottom_prosperity.json', 'r', encoding='utf-8') as f:
    bp = json.load(f)
with open('visualization/data/group_summary.json', 'r', encoding='utf-8') as f:
    gs = json.load(f)
with open('visualization/data/job_transitions.json', 'r', encoding='utf-8') as f:
    jt = json.load(f)
with open('visualization/data/flow_edges.json', 'r', encoding='utf-8') as f:
    fe = json.load(f)
with open('visualization/data/employer_monthly.json', 'r', encoding='utf-8') as f:
    em = json.load(f)

print('=== 1. cf 13月 变化率 ===')
print('工资:', round((cf[-1]['avgWage']/cf[1]['avgWage']-1)*100, 1), '%')
print('支出:', round((cf[-1]['avgTotalCost']/cf[1]['avgTotalCost']-1)*100, 1), '%')
print('净结余:', round((cf[-1]['avgNetBalance']/cf[1]['avgNetBalance']-1)*100, 1), '%')
print('储蓄率差:', round((cf[-1]['savingsRate']-cf[1]['savingsRate'])*100, 1), 'pp')
print('中位 vs 平均 工资 (13月):')
diffs = []
for r in cf[1:]:
    d = r['avgWage'] - r['medianWage']
    diffs.append(d)
    print(' ', r['month'], ': avg-median =', round(d, 0))
print('平均差:', round(sum(diffs)/len(diffs), 0), '最小', round(min(diffs),0), '最大', round(max(diffs),0))

print()
print('=== 2. cb 余额 ===')
print('2022-04 avg:', round(cb[1]['avgBalance'],0), 'median:', round(cb[1]['medianBalance'],0))
print('2022-12 avg:', round(cb[9]['avgBalance'],0), 'median:', round(cb[9]['medianBalance'],0))
print('2023-04 avg:', round(cb[-1]['avgBalance'],0), 'median:', round(cb[-1]['medianBalance'],0))
print('13月倍数 (avg):', round(cb[-1]['avgBalance']/cb[1]['avgBalance'], 1))
print('2022-12 变化率:', round((cb[9]['avgBalance']/cb[1]['avgBalance']-1)*100, 1), '%')
print('2023-04 变化率:', round((cb[-1]['avgBalance']/cb[1]['avgBalance']-1)*100, 1), '%')
print('avg-median 差:')
for r in [cb[1], cb[9], cb[-1]]:
    print(' ', r['month'], ':', round(r['avgBalance']-r['medianBalance'], 0))

print()
print('=== 3. fsd 财务状态 ===')
for f in fsd:
    total = f.get('Stable',0) + f.get('Unstable',0) + f.get('Unknown',0)
    if total > 0:
        print(' ', f['month'], 'Stable', round(f.get('Stable',0)/total*100,1), 'Unstable', round(f.get('Unstable',0)/total*100,1), 'Unknown', round(f.get('Unknown',0)/total*100,1))

print()
print('=== 4. 5 类企业分布 (全) ===')
type_count = Counter(e['businessType'] for e in emp)
for t, c in type_count.items():
    print(' ', t, ':', c)
print('总:', sum(type_count.values()))

print()
print('=== 5. Top 5 / Bot 5 ===')
for d in tp[:5]:
    print(' Top E'+str(d['employerId']), 'prosp=', round(d['avgProsperity'],3), 'emp=', round(d['avgEmployees'],1), 'wage=', round(d['avgHourlyRate'],1), 'turnover=', round(d['avgTurnover']*100,1), '%')
for d in bp[:5]:
    print(' Bot E'+str(d['employerId']), 'prosp=', round(d['avgProsperity'],3), 'emp=', round(d['avgEmployees'],1), 'wage=', round(d['avgHourlyRate'],1), 'turnover=', round(d['avgTurnover']*100,1), '%')
avg_top5_emp = sum(d['avgEmployees'] for d in tp[:5]) / 5
avg_top5_wage = sum(d['avgHourlyRate'] for d in tp[:5]) / 5
avg_bot5_emp = sum(d['avgEmployees'] for d in bp[:5]) / 5
avg_bot5_wage = sum(d['avgHourlyRate'] for d in bp[:5]) / 5
print('Top 5 均员工:', round(avg_top5_emp, 1), '均时薪:', round(avg_top5_wage, 2))
print('Bot 5 均员工:', round(avg_bot5_emp, 1), '均时薪:', round(avg_bot5_wage, 2))

print()
print('=== 6. 4 群体 ===')
for g in gs:
    n = g.get('participantCount', g.get('count', 0))
    print(' ', g['group'], ': n=', n, 'wage=', round(g['avgWage'],0), 'cost=', round(g['avgCost'],0), 'net=', round(g['avgNetBalance'],0), 'sav=', round(g['avgSavingsRate']*100,1), '% ci=', round(g['avgCostIncomeRatio']*100,1), '% shelter=', round(g.get('avgShelter',0),0), 'edu=', round(g.get('avgEducation',0),0))

print()
print('=== 7. 群体倍数 ===')
high = [g for g in gs if '高学历' in g['group']]
low = [g for g in gs if '低学历' in g['group']]
high_wage = sum(g['avgWage'] for g in high)/len(high)
low_wage = sum(g['avgWage'] for g in low)/len(low)
print('高学历平均工资:', round(high_wage, 0))
print('低学历平均工资:', round(low_wage, 0))
print('高/低学历工资比:', round(high_wage/low_wage, 2))
high_cost = sum(g['avgTotalCost'] for g in high)/len(high)
low_cost = sum(g['avgTotalCost'] for g in low)/len(low)
print('高/低学历支出比:', round(high_cost/low_cost, 3))
high_net = sum(g['avgNetBalance'] for g in high)/len(high)
low_net = sum(g['avgNetBalance'] for g in low)/len(low)
print('高/低学历净结余比:', round(high_net/low_net, 2))
high_sav = sum(g['avgSavingsRate'] for g in high)/len(high)
low_sav = sum(g['avgSavingsRate'] for g in low)/len(low)
print('高/低学历储蓄率差:', round((high_sav-low_sav)*100, 1), 'pp')

# 群体 占比
print()
print('=== 8. 群体占比 ===')
total_count = sum(g.get('participantCount', g.get('count', 0)) for g in gs)
print('总人数:', total_count)
for g in gs:
    n = g.get('participantCount', g.get('count', 0))
    print(' ', g['group'], ':', n, '(', round(n/total_count*100, 1), '%)')
high_total = sum(g.get('participantCount', g.get('count', 0)) for g in high)
low_total = sum(g.get('participantCount', g.get('count', 0)) for g in low)
print('高学历合计:', high_total, '(', round(high_total/total_count*100, 1), '%)')
print('低学历合计:', low_total, '(', round(low_total/total_count*100, 1), '%)')

print()
print('=== 9. Q3 流动 ===')
print('总job_transitions:', len(jt))
type_counter = Counter(j.get('transitionType', '?') for j in jt)
print('跳槽类型:', dict(type_counter))

# 唯一跳槽者
unique_jumpers = set()
for j in jt:
    if j.get('participantId'):
        unique_jumpers.add(j['participantId'])
print('唯一跳槽者:', len(unique_jumpers))

# 11 条 count >= 2
print('count >= 2 的边:', sum(1 for f in fe if f.get('count', 1) >= 2))
print('count >= 2 合计人次:', sum(f.get('count', 1) for f in fe if f.get('count', 1) >= 2))

# E1332
print('E1332 流动:')
for f in fe:
    if f.get('toEmployerId') == 1332 or f.get('fromEmployerId') == 1332:
        print(' ', f)

# 月份
month_count = Counter(j['date'][:7] for j in jt)
print('跳槽月分布:', sorted(month_count.items()))

# 一般→一般
gen_gen = sum(f.get('count', 1) for f in fe if emp[f['fromEmployerId']]['businessType']=='一般企业' and emp[f['toEmployerId']]['businessType']=='一般企业')
print('一般→一般:', gen_gen)
# 净流出
outflow = {}
inflow = {}
for f in fe:
    f_t = emp[f['fromEmployerId']]['businessType']
    t_t = emp[f['toEmployerId']]['businessType']
    c = f.get('count', 1)
    outflow[f_t] = outflow.get(f_t, 0) + c
    inflow[t_t] = inflow.get(t_t, 0) + c
for t in ['大型稳定企业', '高薪高学历型企业', '一般企业', '劳动力密集型企业', '高风险企业']:
    print(' ', t, ': 出', outflow.get(t, 0), '入', inflow.get(t, 0))

# 健康企业 (95 家)
print()
print('=== 10. 健康企业 (65+30=95家) ===')
emp_map = {e['employerId']: e for e in emp}
by_emp = {}
for d in em:
    eid = d['employerId']
    if eid not in by_emp:
        by_emp[eid] = {'health':0,'turnover':0,'emp':0,'count':0}
    by_emp[eid]['health'] += d['healthScore']
    by_emp[eid]['turnover'] += d['turnoverRate']
    by_emp[eid]['emp'] += d['avgEmployees']
    by_emp[eid]['count'] += 1
healthy_emps = [k for k, v in by_emp.items() if emp_map[k]['businessType'] in ['大型稳定企业', '高薪高学历型企业']]
print('健康企业数:', len(healthy_emps))
emps = [by_emp[k] for k in healthy_emps]
print('平均员工:', round(sum(e['emp']/e['count'] for e in emps)/len(emps), 1))
print('平均时薪: 需查 tp')
# 实际从tp查 65 大型稳定+30高薪高学历的所有数据
# 健康企业 平均员工 6-8
# 但 65+30 应该是全部95家
all_health = []
for e_id in healthy_emps:
    e_info = by_emp[e_id]
    b = emp_map[e_id]['businessType']
    all_health.append({
        'id': e_id,
        'type': b,
        'avg_emp': e_info['emp']/e_info['count'],
        'avg_turnover': e_info['turnover']/e_info['count'],
        'avg_health': e_info['health']/e_info['count']
    })
emps_arr = [a['avg_emp'] for a in all_health]
print('  员工范围:', round(min(emps_arr), 1), '~', round(max(emps_arr), 1), '均', round(sum(emps_arr)/len(emps_arr), 1))
turns = [a['avg_turnover']*100 for a in all_health]
print('  流动率范围:', round(min(turns), 1), '%~', round(max(turns), 1), '% 均', round(sum(turns)/len(turns), 2), '%')
# 时薪需要查 employers
wages = []
for a in all_health:
    # 用 tp 数据 但我们这里直接查
    pass
# 改用 tp 查
for d in tp:
    if d['employerId'] in healthy_emps:
        wages.append(d['avgHourlyRate'])
        # 也要查非 Top 5 的大型稳定 / 高薪高学历
# 还是要查
print('  95 家健康企业的 6-8 员工 / 时薪 22-32 / 流动率 0-5%: 需在 system 中查')
# 查 system q3 insights 看具体数据
