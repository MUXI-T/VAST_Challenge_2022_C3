# Challenge 3 数据清洗输出

> **执行方案**：`Challenge3_数据清洗完整执行方案.md`  
> **负责组员**：张轩郡（组员1 · 数据架构主程）  
> **清洗日期**：2026-06-07  
> **原始数据**：VAST Challenge 2022 — Engagement市数字孪生数据集  

---

## 一、清洗总览

| 项目 | 数值 |
|:---|:---|
| 处理原始行数 | ~1.18 亿行（72个StatusLogs + 3个Journal + 8个Attribute表） |
| 覆盖时间 | 2022-03 ~ 2023-05（主分析: 2022-04 ~ 2023-04） |
| 企业数 | 253家（251家有员工记录） |
| 居民数 | 1,011人 |
| 输出文件 | 15个（12 CSV + 2 JSON + 1 Markdown） |

### 已知数据问题处理

| 问题 | 处理方式 |
|:---|:---|
| StatusLogs 1.14亿行 / 16.5GB | 逐文件读取 + chunksize + usecols列裁剪 |
| 72号文件NA值导致Integer报错 | 所有72文件统一 `dtype={'jobId': str, 'apartmentId': str}` |
| FinancialJournal 1,113行重复 | 读取后去重 |
| 2023年5月数据不完整 | 主分析截断到4月，5月保留但标注 |
| RentAdjustment仅131条 | 保留但标注"仅供参考" |
| Buildings.maxOccupancy 52%为空 | 聚合计算时排除空值 |

---

## 二、输出文件清单

### 2.1 企业相关（问题1 & 问题3）

#### `employer_profile.csv` — 企业静态画像

| 字段 | 类型 | 说明 |
|:---|:---|:---|
| `employerId` | int | 企业ID（253家） |
| `buildingId` | int | 所在建筑ID |
| `x` | float | 数据坐标X |
| `y` | float | 数据坐标Y |
| `jobCount` | int | 岗位数量 |
| `avgHourlyRate` | float | 平均时薪 |
| `highEduJobRatio` | float | 高学历岗位占比 (Bachelors+Graduate) |
| `businessType` | string | 企业类型：大型稳定/高薪高学历/劳动力密集/小而精/高风险/一般 |

#### `employer_monthly.csv` — 企业月度指标 ⭐核心

| 字段 | 类型 | 说明 |
|:---|:---|:---|
| `month` | string | 月份 YYYY-MM |
| `employerId` | int | 企业ID |
| `avgEmployees` | float | 日均员工数 |
| `inflow` | int | 当月流入人数 |
| `outflow` | int | 当月流出人数 |
| `netChange` | int | 净变化 (inflow - outflow) |
| `turnoverRate` | float | 流动率 = (inflow+outflow)/avgEmployees |
| `avgHourlyRate` | float | 平均时薪（静态） |
| `jobCount` | int | 岗位数（静态） |
| `highEduJobRatio` | float | 高学历岗位占比（静态） |
| `workplaceCheckins` | int | 当月工作签到次数 |
| `healthScore` | float | 企业健康度 [0,1]（问题3） |
| `prosperityScore` | float | 企业繁荣度 [0,1]（问题1） |
| `x` / `y` | float | 坐标 |

**评分算法**：

```
prosperityScore = 0.20×岗位规模 + 0.20×员工规模 + 0.20×工资水平 
                + 0.15×岗位质量 + 0.15×员工增长 + 0.10×稳定性

healthScore = 0.25×员工规模 + 0.20×工资水平 + 0.20×员工增长 
            + 0.25×稳定性 + 0.10×工作活跃度
```

#### `employer_radar_metrics.csv` — 企业六维雷达指标

| 字段 | 说明 | 归一化方式 |
|:---|:---|:---|
| `jobScaleScore` | 岗位规模 | jobCount / max(jobCount) |
| `employeeScaleScore` | 员工规模 | avgEmployees / max(avgEmployees) |
| `wageScore` | 工资水平 | avgHourlyRate / max(avgHourlyRate) |
| `educationScore` | 岗位质量 | highEduJobRatio (已是0~1) |
| `growthScore` | 增长 | max(netChange, 0) / max(max(netChange), 1) |
| `stabilityScore` | 稳定性 | 1 - turnoverRate / max(turnoverRate) |

#### `employer_locations.csv` — 企业地图坐标

| 字段 | 说明 |
|:---|:---|
| `employerId` | 企业ID |
| `buildingId` | 建筑ID |
| `x` / `y` | 数据坐标 |
| `pixelX` / `pixelY` | BaseMap.png 图片坐标 |
| `buildingType` | 建筑类型 (Commercial/Residential/School) |

#### `employer_flow_edges.csv` — 企业间人才流动边

| 字段 | 说明 |
|:---|:---|
| `month` | 月份 |
| `fromEmployerId` / `toEmployerId` | 流出/流入企业 |
| `count` | 流动人数 |
| `fromX`/`fromY` / `toX`/`toY` | 数据坐标 |
| `fromPixelX`/`fromPixelY` / `toPixelX`/`toPixelY` | 图片坐标 |

#### `workplace_checkins.csv` — 企业月度签到

| 字段 | 说明 |
|:---|:---|
| `employerId` | 企业ID（即Workplace venueId） |
| `month` | 月份 |
| `workplaceCheckins` | 签到次数 |

**已验证**：251个Workplace venueId ⊆ 253个employerId，无差异。

---

### 2.2 居民相关（问题2）

#### `resident_monthly.csv` — 居民月度财务 ⭐核心

| 字段 | 类型 | 说明 |
|:---|:---|:---|
| `month` | string | 月份 YYYY-MM |
| `participantId` | int | 居民ID |
| `wage` | float | 工资收入（正数） |
| `foodCost` | float | 食品支出（绝对值） |
| `recreationCost` | float | 娱乐支出（绝对值） |
| `shelterCost` | float | 住房支出（绝对值） |
| `educationCost` | float | 教育支出（绝对值） |
| `rentAdjustment` | float | 租金调整（⚠️ 仅131条，仅供参考） |
| `totalCost` | float | 总支出 = food+recreation+shelter+education |
| `netBalance` | float | 净结余 = wage + rentAdjustment - totalCost |

#### `resident_group_monthly.csv` — 居民群体财务对比

| 字段 | 说明 |
|:---|:---|
| `month` | 月份 |
| `group` | 群体：低学历无孩 / 低学历有孩 / 高学历无孩 / 高学历有孩 |
| `participantCount` | 该群体人数 |
| `avgWage` / `avgCost` / `avgNetBalance` | 平均工资/支出/净结余 |
| `avgFoodCost` / `avgRecreationCost` / `avgShelterCost` / `avgEducationCost` | 分类平均支出 |

**分组规则**：
- 低学历 = Low + HighSchoolOrCollege（609人）
- 高学历 = Bachelors + Graduate（402人）

| 群体 | 人数 |
|:---|:---|
| 低学历无孩 | 405 |
| 高学历无孩 | 305 |
| 低学历有孩 | 204 |
| 高学历有孩 | 97 |

#### `resident_balance_monthly.csv` — 居民账户余额与财务状态

| 字段 | 说明 |
|:---|:---|
| `month` | 月份 |
| `participantId` | 居民ID |
| `avgAvailableBalance` | 月均账户余额（可为负=透支） |
| `financialStatusMode` | 最常见财务状态：Stable/Unstable/Unknown |
| `unstableRatio` | Unstable状态占比 |

---

### 2.3 就业流动（问题3）

#### `participant_job_daily.csv` — 居民每日岗位 ⭐核心

| 字段 | 说明 |
|:---|:---|
| `participantId` | 居民ID |
| `date` | 日期 YYYY-MM-DD |
| `jobId` | 主岗位ID（当天出现最多的jobId） |
| `employerId` | 所属企业ID（通过Jobs表映射） |

**主岗位计算规则**：
1. 当天只有一个jobId → 直接取该jobId
2. 当天有多个jobId → 取出现次数最多的
3. 00:00~05:59 记录归属前一天

#### `job_transition.csv` — 跳槽记录

| 字段 | 说明 |
|:---|:---|
| `participantId` | 居民ID |
| `date` | 跳槽日期 |
| `fromJobId` / `toJobId` | 原/新岗位ID |
| `fromEmployerId` / `toEmployerId` | 原/新企业ID |
| `fromX`/`fromY` / `toX`/`toY` | 原/新企业坐标 |
| `transitionType` | employment/unemployment/job_change/same_employer |

---

### 2.4 空间数据

#### `building_polygons.json` — 建筑多边形

```json
[{
  "buildingId": 1,
  "buildingType": "Commercial",
  "polygon": [[x1,y1], [x2,y2], ...],
  "centroidX": 123.4,
  "centroidY": 567.8
}, ...]
```

#### `map_bounds.json` — 坐标映射参数

```json
{
  "minX": -4713.6, "maxX": 2630.0,
  "minY": 32.6, "maxY": 7836.5,
  "imageWidth": 1076, "imageHeight": 1144,
  "yAxisInverted": true
}
```

**映射公式**：
```
pixelX = (x - minX) / (maxX - minX) × imageWidth
pixelY = imageHeight - (y - minY) / (maxY - minY) × imageHeight
```

---

### 2.5 备用数据

| 文件 | 说明 |
|:---|:---|
| `restaurant_checkins.csv` | 餐厅月度签到（20家 × 15月） |
| `pub_checkins.csv` | 酒吧月度签到（12家 × 15月） |

---

## 三、前端对接建议

### 问题1（企业繁荣）→ 使用 `employer_monthly.csv`
- 繁荣矩阵：X轴=月度客流增长率，Y轴=营收增长率
- 堆叠面积图：按businessType分组展示prosperityScore趋势
- 散点图：筛选"高风险企业"（prosperityScore持续下降）

### 问题2（居民财务）→ 使用 `resident_group_monthly.csv` + `resident_monthly.csv`
- 剪刀差折线图：avgWage vs avgCost
- 雷达图：各群体支出结构（foodCost/recreationCost/shelterCost/educationCost）
- 净结余箱线图：按group分组

### 问题3（就业流动）→ 使用 `employer_monthly.csv` + `employer_locations.csv` + `employer_flow_edges.csv`
- 地图热力：employer_locations的pixelX/Y打点 + healthScore/颜色映射
- 人才流向：employer_flow_edges → 桑基图或飞线图
- 企业健康排序：按healthScore降序

### 综合仪表盘
- `employer_radar_metrics.csv` → ECharts雷达图（选典型企业对比）
- `employer_profile.businessType` → 筛选器/图例分组

---

## 四、清洗脚本

| 脚本 | 输入 | 输出 |
|:---|:---|:---|
| `step1_static_tables.py` | Attributes/*.csv | employer_profile, employer_locations, building_polygons, map_bounds |
| `step2_financial_journal.py` | FinancialJournal.csv | resident_monthly, resident_group_monthly |
| `step3_status_logs.py` | StatusLogs1~72.csv | participant_job_daily, resident_balance_monthly |
| `step4_job_transitions.py` | participant_job_daily | job_transition, employer_flow_edges |
| `step5_checkin_journal.py` | CheckinJournal.csv | workplace_checkins, restaurant_checkins, pub_checkins |
| `step6_employer_metrics.py` | 上述全部 | employer_monthly, employer_radar_metrics, 更新employer_profile |

**运行方式**：按序号逐个执行，后一步依赖前一步输出。
```bash
# 方式 A：在 data-cleaning/ 目录下逐个执行
cd data-cleaning
python scripts/step1_static_tables.py
python scripts/step2_financial_journal.py
python scripts/step3_status_logs.py
python scripts/step4_job_transitions.py
python scripts/step5_checkin_journal.py
python scripts/step6_employer_metrics.py
```

**方式 B（推荐，全平台统一）**：直接调用仓库根目录的统一入口。
```bash
# Windows（PowerShell / cmd 均可）
cd ..
run_all.bat all            # 跑 step1~6 + visualization/build_data.py

# Linux / macOS
cd ..
make all                   # 同上
```

**方式 C**：只刷新前端 JSON，不重跑清洗（数据已就绪时使用）。
```bash
python visualization/build_data.py
# 或
# Windows: run_all.bat frontend
# Linux:   make frontend
```

**默认路径规则**：
- 原始数据默认读取 `../2022vast.mc/VAST-Challenge-2022/Datasets`
- 输出默认写入 `data-cleaning/output/`
- 若实际目录不同，可通过环境变量覆盖：
  - `VAST_DATASETS_DIR`
  - `WORK4_OUTPUT_DIR`

---

## 五、注意事项

1. **跳槽数据偏少**：仅283次跨企业跳槽，集中在2022-03~04月。VAST模拟数据中就业市场较为稳定，这是数据特性而非清洗错误。
2. **turnoverRate极值**：极小型企业（日均员工<1人）流动率可能偏高（最高16.0），归一化已用全局最大值处理。
3. **RentAdjustment**：仅131条记录（72人），语义不明确，已保留但建议不纳入主分析。
4. **2022-03月**：数据起始月，可能有不完整效应，建议作为"参考月"而非主分析基准。
5. **availableBalance可为负**：透支是正常数据，清洗时未过滤。

---

> 📬 问题反馈 → 张轩郡
