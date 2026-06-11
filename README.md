# work4 · VAST Challenge 2022 MC3

本目录是 VAST Challenge 2022 Mini-Challenge 3（Economic）课程项目的当前实现版本，包含：

- `data-cleaning/`：数据清洗脚本、清洗说明、清洗输出
- `visualization/`：前端可视化页面、前端 JSON 数据、截图素材
- `tools/qa/`：数据核对、页面检查、截图诊断等辅助脚本
- `tools/screenshots/`：整页截图与裁剪脚本
- `解答.md`：作业解答报告
- `流动性和繁荣度方案.md`：方案设计文档

## 当前统一口径

- 原始数据覆盖：`2022-03 ~ 2023-05`
- 前端展示窗口：`2022-03 ~ 2023-04`
- 完整分析月：`2022-04 ~ 2023-04`，共 `13` 个完整月
- `2022-03`：作为初始化观察月保留
- `2023-05`：因数据不完整，不进入前端主展示窗口
- 企业总数：`253`
- 有员工记录的企业：`251`
- 居民数：`1,011`

## 目录结构

```text
work4/
├── data-cleaning/
│   ├── scripts/
│   ├── output/
│   └── README.md
├── visualization/
│   ├── index.html
│   ├── css/
│   ├── js/
│   ├── lib/                  # 内置 ECharts（不依赖外网）
│   ├── data/                 # 19 个前端 JSON
│   ├── screenshots/          # 21 张图表 + 4 张整页（生成产物）
│   ├── build_data.py
│   └── README.md
├── tools/
│   ├── qa/                   # 数据核对 / 页面检查
│   ├── screenshots/          # 整页截图 / 裁剪脚本
│   └── README.md
├── run_all.bat               # 统一入口（Windows）：全量 / frontend / serve / clean
├── Makefile                  # 统一入口（Linux · macOS）：make all / frontend / serve / clean
├── package.json              # Node 辅助依赖（Puppeteer 截图 / 巡检，需 Node 18+）
├── package-lock.json
├── 解答.md
├── 流动性和繁荣度方案.md
├── requirements.txt
└── .gitignore
```

## 运行方式

> **推荐**：使用统一的入口脚本（`run_all.bat` for Windows / `Makefile` for Linux·macOS），避免手动拼装多步命令。下面说明两种用法：
> - **全量重跑**（清洗 + 前端）：`run_all.bat` 或 `make all`
> - **仅刷新前端数据**（CSV 已就绪）：`run_all.bat frontend` 或 `make frontend`

### 0. 一键运行（推荐）

#### Windows

```bat
:: 全量重跑：data-cleaning 6 个 step + visualization/build_data.py
run_all.bat

:: 仅刷新前端 JSON（已清洗的 CSV 仍在时使用）
run_all.bat frontend

:: 仅启动本地 HTTP 服务（端口 8765）
run_all.bat serve

:: 清空前端生成产物
run_all.bat clean
```

#### Linux / macOS

```bash
make all        # 全量重跑
make frontend   # 仅刷新前端 JSON
make serve      # 启动本地 HTTP 服务
make clean      # 清空前端生成产物
```

### 1. 重建前端 JSON 数据

如果想手动执行，先确保已安装 `requirements.txt` 中的 Python 依赖，然后在项目根目录执行：

```bash
python visualization/build_data.py
```

这一步会把 `data-cleaning/output/` 中的清洗结果转换为 `visualization/data/` 下的前端 JSON。

### 2. 启动可视化页面

进入 `visualization/` 目录后，使用本地 HTTP 服务打开：

```bash
cd visualization
python -m http.server 8765
```

浏览器访问：

```text
http://localhost:8765/index.html
```

不要直接双击 `index.html`，否则浏览器会因 `fetch()` 的本地文件限制导致数据加载失败。

### 3. 辅助检查与截图脚本

- 页面/数据检查脚本：`tools/qa/`
- 截图与裁剪脚本：`tools/screenshots/`
- Node 辅助依赖声明：`package.json`（主要用于 Puppeteer 截图与页面巡检脚本，**需 Node 18+**）
- 前端图表依赖已内置到：`visualization/lib/echarts.min.js`
- `visualization/screenshots/` 中的 PNG 属于生成产物；如果页面代码已变更但截图未重跑，这些图片可能是旧版本结果，不应直接当作最终答辩证据。

## 数据来源

- 原始数据：IEEE VAST Challenge 2022 / Engagement, Ohio
- 当前工作区中的原始数据目录：
  `D:\MysoftWare\worksave\Looking\teamwork\2022vast.mc\VAST-Challenge-2022\Datasets`

## 说明

- 本项目的“繁荣度”“健康度”均为代理指标，不等同于真实营业额或利润。
- Q3 的流动性分析应理解为“启动期岗位重分配快照 + 后续稳态”，而非持续性的全年高频人才流动。
- 当前前端已改为项目内本地引用 `ECharts 5.4.3`，老师侧无需额外安装，也不依赖外网。
