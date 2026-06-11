# Engagement 市经济可视化分析系统 · 使用说明

本目录包含 VAST Challenge 2022 MC3 经济问题的完整可视化解答系统。

## 快速启动

```bash
# 1. 进入可视化目录
cd visualization

# 2. 启动本地 HTTP 服务器（重要：必须用 HTTP，不能直接打开 HTML）
python -m http.server 8765

# 3. 浏览器访问
# http://localhost:8765/index.html
```

> ⚠️ **必须用 HTTP 服务器访问**！浏览器对 `file://` 协议下的 `fetch()` 有限制，直接打开 HTML 会导致数据加载失败。

## 系统结构

```
work4/
├── run_all.bat               # 统一入口（Windows）：run_all.bat [all|frontend|serve|clean]
├── Makefile                  # 统一入口（Linux · macOS）：make all / frontend / serve / clean
├── package.json              # Node 辅助依赖（QA / 截图脚本，需 Node 18+）
├── data-cleaning/
│   ├── scripts/              # step1~step6 清洗脚本
│   ├── output/               # 清洗结果 CSV / JSON
│   └── README.md
├── tools/
│   ├── qa/                   # 数据核对、页面检查、截图诊断脚本
│   ├── screenshots/          # 整页截图、裁剪与浏览器辅助脚本
│   └── README.md
├── visualization/
│   ├── index.html            # 单页应用入口
│   ├── BaseMap.png           # 官方城市地图（Q1/Q3 以 SVG viewBox 内嵌渲染）
│   ├── css/style.css         # 主题样式（深色风格）
│   ├── js/
│   │   ├── data.js           # 数据加载（fetch + cache）
│   │   ├── utils.js          # 工具函数（ECharts 主题 + 建筑多边形渲染 + 月份窗口）
│   │   ├── overview.js       # 城市总览模块
│   │   ├── q1_prosperity.js  # Q1 企业繁荣度模块
│   │   ├── q2_residents.js   # Q2 居民财务健康模块
│   │   ├── q3_employers.js   # Q3 雇主健康与就业流动模块
│   │   └── main.js           # Tab 切换控制器
│   ├── lib/echarts.min.js    # 本地 ECharts 5.4.3（不依赖外网）
│   ├── data/                 # 19 个前端 JSON 数据文件（含 commercial_buildings / map_bounds）
│   ├── screenshots/          # 21 张图表 + 4 张整页截图（生成产物）
│   ├── build_data.py         # 数据预处理脚本
│   └── check_data.py         # 数据验证脚本
└── 解答.md                   # 完整解答报告
```

## 功能模块

### 📍 城市总览
- 6 个核心 KPI 卡片（繁荣度、健康度、流动率、工资、净结余、跳槽次数）
- 城市整体繁荣度/健康度/流动率时间趋势
- 企业类型分布

### 🏢 Q1 · 企业繁荣与衰退
- Top 15 / Bottom 15 繁荣度企业排名
- 繁荣度 × 流动率 象限图
- 各类型企业繁荣度箱线图
- 城市繁荣度地图（散点 + 商业建筑轮廓底图，采用统一像素坐标近似配准）
- 单企业六维雷达图（可点击切换企业）

### 💰 Q2 · 居民财务健康
- 城市月均工资 vs 支出 vs 净结余折线
- 支出/收入比 + 储蓄率双轴图
- 四类群体财务对比（按完整分析窗口动态选取代表月份）
- 居民账户余额 + 财务状态分布
- 净结余人×月热力图

### 🔄 Q3 · 雇主健康与就业流动
- 启动期人才流动地图（SVG viewBox + BaseMap.png 嵌入 + 商业建筑轮廓 + 二次贝塞尔流动线，可点击企业切换专属流向）
- 启动期时间轴辅图（按日展开 2022-03 ~ 2022-04，后续稳态阶段压缩展示）
- 企业间流动桑基图（按 businessType 聚合）
- 健康度 Top 10 + 高流失 Top 10
- 跳槽类型与时序

## 重新生成数据

如果清洗后的数据有更新，可以重新运行数据预处理脚本：

```bash
# 仅刷新前端 JSON（推荐，已清洗的 CSV 仍在时使用）
python build_data.py

# 或使用仓库根目录的统一切入口：
# Windows:  cd .. && run_all.bat frontend
# macOS:    cd .. && make frontend
```

## 当前时间口径

- 原始数据覆盖：`2022-03 ~ 2023-05`
- 前端展示窗口：`2022-03 ~ 2023-04`
- 完整分析月：`2022-04 ~ 2023-04`（13 个完整月）
- `2022-03` 作为初始化观察月保留
- `2023-05` 因不完整被排除在主展示窗口之外

## 截图与依赖说明

- `screenshots/` 目录中的 PNG 是生成产物，不保证始终与当前代码同步。
- 答辩前建议**显式确认一次**："页面最终版"和"截图最终版"是否锁在同一提交上；如不同步，请使用项目根目录下的 `tools/screenshots/` 脚本重新生成。
- 当前页面已内置本地 `ECharts 5.4.3`：`visualization/lib/echarts.min.js`。
- 因此前端运行不依赖外网；只需本地 HTTP 服务即可正常加载图表。
- `tools/qa/` 与 `tools/screenshots/` 中 Puppeteer 脚本需 Node 18+；前端页面本身不依赖 Node，老师/答辩现场无需安装 Node。
- 仓库根目录的 `run_all.bat`（Windows）/ `Makefile`（Linux·macOS）提供统一入口，详见根 `README.md`。

## 配色规范

- 🟢 绿色 `#4ade80`：繁荣/健康/正面指标
- 🔴 红色 `#f87171`：衰退/风险/负面指标
- 🟡 黄色 `#fbbf24`：警示/中等
- 🔵 蓝色 `#4f8cff`：主色/中性
- 🟣 紫色 `#a78bfa`：高学历群体
- 🌸 粉色 `#f472b6`：备选

## 浏览器兼容性

- ✅ Chrome 100+ (推荐)
- ✅ Edge 100+
- ✅ Firefox 100+
- ✅ Safari 15+
- ❌ IE 不支持

## 技术栈

- ECharts 5.4.3（项目内本地文件 `lib/echarts.min.js`）
- 原生 JavaScript ES6+（无构建工具）
- 原生 CSS3（深色主题 + 响应式）
- 单页应用（SPA）+ Tab 懒加载
