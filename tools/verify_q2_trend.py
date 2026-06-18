import json
d = json.load(open('visualization/data/city_financial.json'))
print(f"Months: {len(d)}, First: {d[0]['month']}, Last: {d[-1]['month']}")
print('---')
for x in d:
    print(f"{x['month']}: wage={x['avgWage']:.2f} cost={x['avgTotalCost']:.2f} net={x['avgNetBalance']:.2f} cost/income%={x['costIncomeRatio']*100:.1f} savings%={x['savingsRate']*100:.1f}")
print('---')
first = d[0]
last = d[-1]
wageChg = (last['avgWage'] - first['avgWage']) / first['avgWage'] * 100
costChg = (last['avgTotalCost'] - first['avgTotalCost']) / first['avgTotalCost'] * 100
netChg  = (last['avgNetBalance'] - first['avgNetBalance']) / first['avgNetBalance'] * 100
savChg  = (last['savingsRate'] - first['savingsRate']) * 100
print(f"From {first['month']} to {last['month']}:")
print(f"  avgWage:   {first['avgWage']:.2f} -> {last['avgWage']:.2f}  ({wageChg:+.1f}%)")
print(f"  avgCost:   {first['avgTotalCost']:.2f} -> {last['avgTotalCost']:.2f}  ({costChg:+.1f}%)")
print(f"  avgNet:    {first['avgNetBalance']:.2f} -> {last['avgNetBalance']:.2f}  ({netChg:+.1f}%)")
print(f"  savings%:  {first['savingsRate']*100:.1f}% -> {last['savingsRate']*100:.1f}%  ({savChg:+.1f} pp)")
print(f"  cost/income%: {first['costIncomeRatio']*100:.1f}% -> {last['costIncomeRatio']*100:.1f}%  ({(last['costIncomeRatio']-first['costIncomeRatio'])*100:+.1f} pp)")
