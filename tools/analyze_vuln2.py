import json
from collections import defaultdict, Counter

# 看财务脆弱型群体的真实定义
# 1. 检查 Stable/Unstable 与群体的关系
b = json.load(open('visualization/data/resident_balance.json','r',encoding='utf-8'))
g = json.load(open('visualization/data/resident_groups.json','r',encoding='utf-8'))
rm = json.load(open('visualization/data/resident_monthly.json','r',encoding='utf-8'))

# resident_balance 有什么字段
print("resident_balance sample:", b[0] if b else 'empty')
print("resident_balance keys:", list(b[0].keys()) if b else [])

# 看 Unstable 居民的群体分布
# 先建立 participantId -> group 映射 (基于 resident_groups 中的人口统计)
print("\nresident_groups sample:", g[0] if g else 'empty')

# 看 resident_monthly 有没有 group 字段
print("\nresident_monthly sample:", rm[0] if rm else 'empty')
print("resident_monthly keys:", list(rm[0].keys()) if rm else [])
