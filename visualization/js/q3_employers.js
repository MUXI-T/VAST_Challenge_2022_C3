/* ============================================
   Q3 · 雇主健康与就业流动可视化模块
   ============================================ */

const Q3Employers = (() => {
    let charts = [];
    let dataStore = null;
    const BIZTYPE_SHORT = {
        "一般企业": "一般",
        "大型稳定企业": "大型稳定",
        "高薪高学历型企业": "高薪高学历",
        "劳动力密集型企业": "劳密型",
        "高风险企业": "高风险",
    };
    // 流动线用月：展示初始化观察月
    let flowMonth = "2022-03";
    // 健康度/最新月指标用月：展示窗口的最末完整月
    let latestMonth = "2023-04";

    async function render(data) {
        dataStore = data;
        charts = [];
        flowMonth = data.emMeta?.initObservationMonth || "2022-03";
        latestMonth = data.emMeta?.displayWindow?.end || "2023-04";

        renderFlowMap();
        renderHealthScatter();
        renderMonthFlow();
        renderHealthRank();
        renderHealthBoxplot();
        renderTransitionType();
        renderTransitionTime();
        renderInsights();

        // 绑定流动地图：模式切换按钮
        document.querySelectorAll("#q3-mode-toggle .mode-btn").forEach(btn => {
            btn.addEventListener("click", () => setPointColorMode(btn.dataset.mode));
        });

        Utils.resizeAll(charts);
    }

    // 当前选中的企业（点击地图后过滤其流入/流出；null = 默认总览）
    let selectedEmployerId = null;
    // 流动地图散点着色模式：'bizType'（按企业类型）或 'turnover'（按流动率）
    let pointColorMode = "bizType";

    // 按流动率分档的颜色（4 档）
    function turnoverColor(rate) {
        const r = rate * 100;
        if (r === 0) return "#4ade80";        // 绿：无流动
        if (r < 10)  return "#fbbf24";        // 黄：低流动
        if (r < 100) return "#f87171";        // 红：中等流动
        return "#a78bfa";                     // 紫：高流动（异常）
    }

    // 1. 城市人才流动地图（流线图）— 默认仅展示散点，点击企业切换为专属流入/流出
    function renderFlowMap() {
        const c = Utils.initChart("chart-q3-flowmap");
        if (!c) return;
        charts.push(c);

        const b = dataStore.mapBounds;
        const buildings = dataStore.commercialBuildings;

        // 通过 CSS background-image 放置 BaseMap
        const dom = document.getElementById("chart-q3-flowmap");
        if (dom) {
            dom.style.backgroundImage = "url('BaseMap.png')";
            dom.style.backgroundSize = "100% 100%";
            dom.style.backgroundRepeat = "no-repeat";
            dom.style.backgroundPosition = "center";
        }

        // 商业建筑多边形
        const buildingData = buildings.map(b => ({
            coords: b.pixelPolygon
        }));

        // 流动边全集（按月过滤）
        const allEdges = dataStore.flowEdges.filter(e => e.month === flowMonth);

        // 默认总览模式不显示任何流动线，仅在选中企业后才显示其专属流入/流出
        const visibleEdges = selectedEmployerId !== null
            ? allEdges.filter(e =>
                e.fromEmployerId === selectedEmployerId || e.toEmployerId === selectedEmployerId
            )
            : [];

        // 节点位置：默认显示全部企业；选中企业时只高亮它
        const nodeEmp = dataStore.employers;

        const isOverviewMode = selectedEmployerId === null;

        // 流动线数据
        const lines = visibleEdges.map(e => ({
            fromEid: e.fromEmployerId,
            toEid: e.toEmployerId,
            coords: [[e.fromPixelX, e.fromPixelY], [e.toPixelX, e.toPixelY]],
            count: e.count,
            lineStyle: {
                color: e.fromEmployerId === selectedEmployerId ? "#4ade80" : "#f87171",
                width: 1.5 + e.count * 0.8,
                opacity: 0.82
            }
        }));

        // 计算每家企业的平均流动率（用于 turnover 模式 + tooltip）
        const empTurnoverMap = {};
        const tGrouped = {};
        dataStore.emMonthly.forEach(d => {
            if (!tGrouped[d.employerId]) tGrouped[d.employerId] = { s: 0, c: 0 };
            tGrouped[d.employerId].s += d.turnoverRate;
            tGrouped[d.employerId].c += 1;
        });
        Object.entries(tGrouped).forEach(([eid, v]) => {
            empTurnoverMap[+eid] = v.s / v.c;
        });

        c.setOption({
            backgroundColor: "transparent",
            grid: { top: 10, bottom: 30, left: 10, right: 10 },
            tooltip: {
                trigger: "item",
                formatter: (p) => {
                    if (p.seriesType === "lines") {
                        const fEmp = dataStore.employers.find(em => em.employerId === p.data.fromEid);
                        const tEmp = dataStore.employers.find(em => em.employerId === p.data.toEid);
                        const fName = fEmp ? `E${p.data.fromEid}（${fEmp.businessType}）` : `E${p.data.fromEid}`;
                        const tName = tEmp ? `E${p.data.toEid}（${tEmp.businessType}）` : `E${p.data.toEid}`;
                        return `<b>${fName} → ${tName}</b><br/>${p.data.count} 人跳槽`;
                    }
                    if (p.seriesType === "scatter") {
                        const e = dataStore.employers.find(em => em.employerId === p.value[3]);
                        const bt = e ? e.businessType : "";
                        const tRate = empTurnoverMap[p.value[3]] || 0;
                        const outCount = allEdges.filter(ed => ed.fromEmployerId === p.value[3]).reduce((s, ed) => s + ed.count, 0);
                        const inCount = allEdges.filter(ed => ed.toEmployerId === p.value[3]).reduce((s, ed) => s + ed.count, 0);
                        const isSel = selectedEmployerId === p.value[3];
                        const hint = isSel
                            ? `<span style="color:#fbbf24">点击将<strong>隐藏</strong>其流动线</span>`
                            : `<span style="color:#fbbf24">点击将<strong>显示</strong>其流动线</span>`;
                        return `<b>E${p.value[3]}</b> (${bt})<br/>坐标: (${p.value[0].toFixed(0)}, ${p.value[1].toFixed(0)})<br/>流动率: ${(tRate*100).toFixed(1)}%<br/>流出: ${outCount} 人 · 流入: ${inCount} 人<br/>${hint}`;
                    }
                    return "";
                }
            },
            xAxis: { type: "value", min: 0, max: 1076, show: false },
            yAxis: { type: "value", min: 0, max: 1144, show: false, inverse: true },
            series: [
                {
                    name: "企业节点",
                    type: "scatter",
                    // 默认点更大一些：未选 10，选中 16
                    symbolSize: (val) => selectedEmployerId === val[3] ? 16 : 10,
                    data: nodeEmp.map(e => {
                        const isSel = selectedEmployerId === e.employerId;
                        let color;
                        if (isSel) {
                            color = "#fbbf24";
                        } else if (pointColorMode === "turnover") {
                            color = turnoverColor(empTurnoverMap[e.employerId] || 0);
                        } else {
                            color = Utils.BIZTYPE_COLORS[e.businessType] || "#fff";
                        }
                        return {
                            name: "E" + e.employerId,
                            value: [e.pixelX, e.pixelY, e.businessType, e.employerId],
                            itemStyle: {
                                color: color,
                                opacity: 0.95,
                                borderColor: isSel ? "#fff" : "rgba(0,0,0,0.4)",
                                borderWidth: isSel ? 2 : 1
                            }
                        };
                    }),
                    z: 5,
                    cursor: "pointer"
                },
                {
                    name: "人才流动",
                    type: "lines",
                    coordinateSystem: "cartesian2d",
                    data: lines,
                    polyline: false,
                    effect: {
                        show: !isOverviewMode, period: 5, trailLength: 0.4,
                        symbol: "arrow", symbolSize: 8, color: "#fff"
                    },
                    lineStyle: { curveness: isOverviewMode ? 0.22 : 0.3 },
                    z: 2  // 流动线在散点之下，确保点击/hover 散点时不被遮挡
                }
            ]
        });

        // 点击企业节点：选中/取消选中
        c.off("click");
        c.on("click", (params) => {
            if (params.seriesType === "scatter" && params.value && params.value[3] !== undefined) {
                const eid = params.value[3];
                if (selectedEmployerId === eid) {
                    selectedEmployerId = null;  // 再次点击同一企业 → 隐藏线
                } else {
                    selectedEmployerId = eid;   // 选中企业 → 显示其线
                }
                renderFlowMap();
            }
        });
    }

    // 切换散点着色模式
    function setPointColorMode(mode) {
        pointColorMode = mode;
        document.querySelectorAll("#q3-mode-toggle .mode-btn").forEach(btn => {
            btn.classList.toggle("active", btn.dataset.mode === mode);
        });
        document.getElementById("q3-legend-bizType").style.display = mode === "bizType" ? "flex" : "none";
        document.getElementById("q3-legend-turnover").style.display = mode === "turnover" ? "flex" : "none";
        renderFlowMap();
    }

    // 2. 企业间流动桑基图（按 businessType 分组 → 5×5 类型对流动）
    function renderHealthScatter() {
        const c = Utils.initChart("chart-q3-healthscatter");
        if (!c) return;
        charts.push(c);

        const edges = dataStore.flowEdges;
        const empMap = new Map(dataStore.employers.map(e => [e.employerId, e]));

        // 按 businessType 聚合 from → to 的总人次
        const pairMap = new Map();
        edges.forEach(e => {
            const f = empMap.get(e.fromEmployerId);
            const t = empMap.get(e.toEmployerId);
            if (!f || !t) return;
            const key = `${f.businessType}→${t.businessType}`;
            pairMap.set(key, (pairMap.get(key) || 0) + e.count);
        });

        // 5 个 businessType 作为节点（左侧 = 流出源，右侧 = 流入目标）
        const bizTypes = ["一般企业", "大型稳定企业", "高薪高学历型企业", "劳动力密集型企业", "高风险企业"];
        const nodes = [];
        bizTypes.forEach(bt => nodes.push({ name: `流出：${bt}`, itemStyle: { color: Utils.BIZTYPE_COLORS[bt] } }));
        bizTypes.forEach(bt => nodes.push({ name: `流入：${bt}`, itemStyle: { color: Utils.BIZTYPE_COLORS[bt] } }));

        const links = [];
        pairMap.forEach((count, key) => {
            const [from, to] = key.split("→");
            if (bizTypes.includes(from) && bizTypes.includes(to)) {
                links.push({
                    source: `流出：${from}`,
                    target: `流入：${to}`,
                    value: count
                });
            }
        });
        // 按值排序
        links.sort((a, b) => b.value - a.value);

        c.setOption({
            tooltip: {
                trigger: "item",
                triggerOn: "mousemove",
                formatter: (p) => {
                    if (p.dataType === "edge") {
                        const [fromBT, toBT] = [p.data.source.replace("流出：", ""), p.data.target.replace("流入：", "")];
                        const total = links.reduce((s, l) => s + l.value, 0);
                        return `<b>${fromBT} → ${toBT}</b><br/>流动人数: <b>${p.data.value}</b> 人<br/>占比: ${(p.data.value/total*100).toFixed(1)}%`;
                    }
                    if (p.dataType === "node") {
                        const totalIn = links.filter(l => l.target === p.name).reduce((s, l) => s + l.value, 0);
                        const totalOut = links.filter(l => l.source === p.name).reduce((s, l) => s + l.value, 0);
                        return `<b>${p.name}</b><br/>流出: ${totalOut} 人<br/>流入: ${totalIn} 人`;
                    }
                    return "";
                }
            },
            series: [{
                type: "sankey",
                left: 40, right: 120, top: 20, bottom: 20,
                nodeWidth: 16,
                nodeGap: 18,
                layoutIterations: 64,
                emphasis: { focus: "adjacency" },
                data: nodes,
                links: links,
                label: {
                    color: "#e8ecf5", fontSize: 11,
                    formatter: (p) => {
                        const full = p.name.replace(/^(流出|流入)：/, "");
                        return BIZTYPE_SHORT[full] || full;
                    }
                },
                lineStyle: {
                    color: "gradient",
                    curveness: 0.5,
                    opacity: 0.55
                }
            }]
        });
    }

    // 3. 月度企业流入/流出趋势（启动期按日展开，稳态压缩）
    function renderMonthFlow() {
        const c = Utils.initChart("chart-q3-monthflow");
        if (!c) return;
        charts.push(c);

        const ts = dataStore.transitionSummary || {};
        const jt = dataStore.jobTransitions || [];

        // 统计每日跳槽数量
        const dailyCounts = {};
        jt.forEach(d => {
            dailyCounts[d.date] = (dailyCounts[d.date] || 0) + 1;
        });

        // 获取所有活跃日期并排序
        const activeDays = Object.keys(dailyCounts).sort();

        // 将日期分为详细展开期（2022-03, 2022-04）和稳态期
        const detailedDays = activeDays.filter(d => d.startsWith("2022-03") || d.startsWith("2022-04"));
        const steadyMonths = ["2022-05", "2022-06", "2022-07", "2022-08", "2022-09", "2022-10", "2022-11", "2022-12", "2023-01", "2023-02", "2023-03", "2023-04"];

        // 构建时间轴数据
        const timeline = [];
        
        // 详细展开期：按日显示
        detailedDays.forEach(date => {
            timeline.push({
                key: date,
                label: date.slice(5), // MM-DD
                fullLabel: date,
                value: dailyCounts[date],
                kind: "day"
            });
        });

        // 稳态期：压缩显示
        if (steadyMonths.length > 0) {
            timeline.push({
                key: "ellipsis",
                label: "⋯",
                fullLabel: "稳态期（无流动）",
                value: null,
                kind: "ellipsis"
            });
            // 将稳态月份分组显示
            const steadyGroups = [
                { months: ["2022-05", "2022-06", "2022-07", "2022-08"], label: "05~08" },
                { months: ["2022-09", "2022-10", "2022-11", "2022-12"], label: "09~12" },
                { months: ["2023-01", "2023-02", "2023-03", "2023-04"], label: "2023-01~04" }
            ];
            steadyGroups.forEach(g => {
                timeline.push({
                    key: g.months[0],
                    label: g.label,
                    fullLabel: `${g.months[0]} ~ ${g.months[g.months.length - 1]}`,
                    value: 0,
                    kind: "period"
                });
            });
        }

        // 计算累计占比
        const totalTransitions = ts.totalTransitions || detailedDays.reduce((sum, d) => sum + dailyCounts[d], 0);
        let running = 0;
        const cumulativeShare = timeline.map(item => {
            if (item.kind === "ellipsis") return null;
            running += item.value || 0;
            return totalTransitions ? +(running / totalTransitions * 100).toFixed(1) : 0;
        });

        // 构建柱状图数据
        const barData = timeline.map(item => {
            if (item.kind === "ellipsis") return { value: null, itemStyle: { color: "transparent" } };
            const color = item.kind === "day" 
                ? (item.value >= 80 ? "#f87171" : item.value >= 40 ? "#fbbf24" : "#4ade80") 
                : "#334155";
            return {
                value: item.value,
                itemStyle: { color, borderRadius: [4, 4, 0, 0] }
            };
        });

        // 更新摘要信息
        const peakDay = detailedDays.reduce((best, d) => 
            dailyCounts[d] > (dailyCounts[best] || 0) ? d : best, detailedDays[0] || "");
        const peakCount = dailyCounts[peakDay] || 0;
        const peakMonth = "2022-03";
        const peakMonthCount = detailedDays.filter(d => d.startsWith("2022-03")).reduce((s, d) => s + dailyCounts[d], 0);
        const peakShare = totalTransitions ? (peakMonthCount / totalTransitions * 100) : 0;

        const summaryDom = document.getElementById("q3-flow-summary");
        if (summaryDom) {
            summaryDom.innerHTML = `
                <div class="q3-flow-summary-card">
                    <span class="label">启动期总量</span>
                    <span class="value">${totalTransitions}</span>
                    <span class="meta">2022-03 ~ 2022-04 共记录跳槽</span>
                </div>
                <div class="q3-flow-summary-card">
                    <span class="label">峰值日</span>
                    <span class="value">${peakCount}</span>
                    <span class="meta">${peakDay} 单日跳槽记录</span>
                </div>
                <div class="q3-flow-summary-note">
                    <b>${peakShare.toFixed(1)}%</b> 的跳槽集中在 2022-03 月。下方时间轴将 <b>启动期（2022-03 ~ 2022-04）</b> 按日展开，
                    峰值出现在 <b>${peakDay}</b>（${peakCount} 条），后续无流动月份压缩为阶段节点。
                </div>
            `;
        }

        c.setOption({
            grid: { top: 34, bottom: 52, left: 46, right: 40 },
            tooltip: {
                trigger: "axis",
                axisPointer: { type: "shadow" },
                formatter: (params) => {
                    const idx = params[0]?.dataIndex ?? 0;
                    const item = timeline[idx];
                    if (!item) return "";
                    if (item.kind === "ellipsis") {
                        return `<b>稳态期分隔</b><br/>后续月份无跳槽记录`;
                    }
                    const countText = item.kind === "day" 
                        ? `${item.value} 条跳槽记录` 
                        : `${item.fullLabel}：0 条跳槽记录`;
                    const share = cumulativeShare[idx];
                    return `<b>${item.fullLabel}</b><br/>${countText}${share !== null ? `<br/>累计覆盖: ${share.toFixed(1)}%` : ""}`;
                }
            },
            legend: {
                top: 0,
                itemWidth: 18,
                itemHeight: 10,
                textStyle: { color: "#a0a8be", fontSize: 11 }
            },
            xAxis: {
                type: "category",
                data: timeline.map(item => item.label),
                axisTick: { alignWithLabel: true },
                axisLabel: {
                    rotate: 35,
                    color: "#a0a8be",
                    fontSize: 9,
                    interval: 0
                }
            },
            yAxis: [
                {
                    type: "value",
                    name: "记录数",
                    nameTextStyle: { color: "#a0a8be", padding: [0, 0, 0, 6] },
                    axisLabel: { color: "#a0a8be" },
                    splitLine: { lineStyle: { color: "rgba(148, 163, 184, 0.18)" } }
                },
                {
                    type: "value",
                    name: "累计占比",
                    min: 0,
                    max: 100,
                    axisLabel: { color: "#a0a8be", formatter: "{value}%" },
                    splitLine: { show: false }
                }
            ],
            series: [
                {
                    name: "跳槽记录数",
                    type: "bar",
                    barMaxWidth: 20,
                    data: barData,
                    markArea: {
                        silent: true,
                        itemStyle: { color: "rgba(79, 140, 255, 0.08)" },
                        data: detailedDays.length ? [[
                            { xAxis: timeline[0].label },
                            { xAxis: timeline[Math.min(detailedDays.length - 1, timeline.length - 1)].label }
                        ]] : []
                    }
                },
                {
                    name: "累计占比",
                    type: "line",
                    yAxisIndex: 1,
                    smooth: 0.25,
                    connectNulls: false,
                    data: cumulativeShare,
                    itemStyle: { color: "#fbbf24" },
                    lineStyle: { width: 2 },
                    symbolSize: 5
                }
            ]
        });
    }

    // 4. 健康度 Top 5 / Bottom 5：柱（健康度）+ 折线（流动率%）
    function renderHealthRank() {
        const c = Utils.initChart("chart-q3-healthrank");
        if (!c) return;
        charts.push(c);

        const em = dataStore.emMonthly;
        const empMap = new Map(dataStore.employers.map(e => [e.employerId, e]));

        // 按企业平均健康度 / 流动率
        const byEmp = {};
        em.forEach(d => {
            if (!byEmp[d.employerId]) byEmp[d.employerId] = { health: 0, turn: 0, count: 0 };
            byEmp[d.employerId].health += d.healthScore;
            byEmp[d.employerId].turn += d.turnoverRate;
            byEmp[d.employerId].count++;
        });

        const arr = Object.entries(byEmp).map(([k, v]) => ({
            employerId: +k,
            avgHealth: v.health / v.count,
            avgTurnover: v.turn / v.count,
            businessType: empMap.get(+k) ? empMap.get(+k).businessType : "一般企业"
        }));

        // Top 5 (健康度最高) + Bottom 5 (健康度最低)
        const top5 = [...arr].sort((a, b) => b.avgHealth - a.avgHealth).slice(0, 5);
        const bot5 = [...arr].sort((a, b) => a.avgHealth - b.avgHealth).slice(0, 5);
        const allData = [...top5, ...bot5];

        // X 轴标签：Top 加 ↑ 标记，Bottom 加 ↓ 标记
        const xLabels = [
            ...top5.map(d => `E${d.employerId}↑`),
            ...bot5.map(d => `E${d.employerId}↓`)
        ];

        c.setOption({
            grid: { top: 50, bottom: 60, left: 60, right: 70 },
            tooltip: {
                trigger: "axis", axisPointer: { type: "cross" },
                formatter: (params) => {
                    const d = allData[params[0].dataIndex];
                    const bar = params.find(p => p.seriesType === "bar");
                    const line = params.find(p => p.seriesType === "line");
                    return `<b>E${d.employerId}</b> (${d.businessType})<br/>
                        健康度: <b style="color:#4ade80">${d.avgHealth.toFixed(3)}</b><br/>
                        流动率: <b style="color:#fbbf24">${(d.avgTurnover*100).toFixed(1)}%</b>`;
                }
            },
            legend: { top: 5, textStyle: { color: "#a0a8be" } },
            xAxis: {
                type: "category",
                data: xLabels,
                axisLabel: { rotate: 45, color: "#a0a8be", fontSize: 11 }
            },
            yAxis: [
                { type: "value", name: "健康度", min: 0, max: 0.8, position: "left" },
                { type: "value", name: "流动率(%)", min: 0, max: 450, position: "right",
                  axisLabel: { formatter: "{value}%" } }
            ],
            series: [
                {
                    name: "健康度", type: "bar",
                    data: allData.map(d => +d.avgHealth.toFixed(3)),
                    itemStyle: {
                        color: (params) => params.dataIndex < 5 ? "#4ade80" : "#f87171",
                        borderRadius: [4, 4, 0, 0]
                    },
                    label: {
                        show: true, position: "top", color: "#a0a8be", fontSize: 10,
                        formatter: (p) => p.value.toFixed(3)
                    }
                },
                {
                    name: "流动率", type: "line", yAxisIndex: 1,
                    data: allData.map(d => +(d.avgTurnover * 100).toFixed(1)),
                    itemStyle: { color: "#fbbf24" },
                    lineStyle: { width: 2 },
                    symbolSize: 7
                }
            ],
            // Top 5 / Bottom 5 之间的虚线分隔：markLine 在 category 轴上
            // 无法精确定位到两类柱子的像素中点，改用 graphic 在渲染后定位
            graphic: {
                elements: [{
                    id: "top5-bot5-divider",
                    type: "line",
                    shape: { x1: 0, y1: 0, x2: 0, y2: 0 },
                    style: { stroke: "#6b7290", lineDash: [4, 4], lineWidth: 1.2 }
                }]
            }
        });

        // 渲染完成后把虚线定位到 Top 5 最后一根和 Bottom 5 第一根柱子的像素中点
        const placeDivider = () => {
            try {
                const x4 = c.convertToPixel({ xAxisIndex: 0 }, 4);
                const x5 = c.convertToPixel({ xAxisIndex: 0 }, 5);
                if (x4 == null || x5 == null || isNaN(x4) || isNaN(x5)) return;
                const midX = (x4 + x5) / 2;
                const yTop = c.convertToPixel({ yAxisIndex: 0 }, 0.8);
                const yBottom = c.convertToPixel({ yAxisIndex: 0 }, 0);
                c.setOption({
                    graphic: {
                        elements: [{
                            id: "top5-bot5-divider",
                            $action: "merge",
                            shape: { x1: midX, y1: yTop, x2: midX, y2: yBottom }
                        }]
                    }
                });
            } catch (e) { /* ignore */ }
        };
        c.on("finished", placeDivider);
    }

    // 4b. 各类型企业健康度对比（箱线图）
    function renderHealthBoxplot() {
        const c = Utils.initChart("chart-q3-healthboxplot");
        if (!c) return;
        charts.push(c);

        const em = dataStore.emMonthly;
        const empMap = new Map(dataStore.employers.map(e => [e.employerId, e]));

        // 按企业聚合平均健康度
        const byEmp = {};
        em.forEach(d => {
            if (!byEmp[d.employerId]) byEmp[d.employerId] = { health: 0, count: 0 };
            byEmp[d.employerId].health += d.healthScore;
            byEmp[d.employerId].count++;
        });
        const arr = Object.entries(byEmp).map(([k, v]) => ({
            employerId: +k,
            avgHealth: v.health / v.count,
            businessType: empMap.get(+k) ? empMap.get(+k).businessType : "一般企业"
        }));

        // 5 类企业按预定义顺序
        const typeOrder = [
            "大型稳定企业",
            "高薪高学历型企业",
            "一般企业",
            "劳动力密集型企业",
            "高风险企业"
        ];
        const typeShort = {
            "大型稳定企业": "大型稳定",
            "高薪高学历型企业": "高薪高学历",
            "一般企业": "一般",
            "劳动力密集型企业": "劳密型",
            "高风险企业": "高风险"
        };
        const typeColor = {
            "大型稳定企业": "#4ade80",
            "高薪高学历型企业": "#a78bfa",
            "一般企业": "#6b7290",
            "劳动力密集型企业": "#fbbf24",
            "高风险企业": "#f87171"
        };

        // 按类型分组收集健康度
        const byType = {};
        arr.forEach(d => {
            if (!byType[d.businessType]) byType[d.businessType] = [];
            byType[d.businessType].push(d.avgHealth);
        });

        // 构造 ECharts boxplot 数据（按预定义顺序）
        const boxData = typeOrder.map(type => {
            const vals = (byType[type] || []).slice().sort((a, b) => a - b);
            if (vals.length === 0) return [0, 0, 0, 0, 0, type];
            const q1 = vals[Math.floor(vals.length * 0.25)];
            const q2 = vals[Math.floor(vals.length * 0.5)];
            const q3 = vals[Math.floor(vals.length * 0.75)];
            return [vals[0], q1, q2, q3, vals[vals.length - 1], type];
        });

        // 散点数据：每个企业一个点（按类型着色）
        const scatterByType = typeOrder.map(type => {
            const items = (byType[type] || []).map(v => [type, v]);
            return { name: type, data: items, itemStyle: { color: "#4f8cff" } };
        });

        c.setOption({
            grid: { top: 30, bottom: 50, left: 60, right: 30 },
            tooltip: {
                trigger: "item",
                formatter: (p) => {
                    if (p.seriesType === "boxplot") {
                        const [min, q1, q2, q3, max, type] = p.value;
                        const n = (byType[type] || []).length;
                        return `<b>${type}</b><br/>
                            最小: ${min.toFixed(3)}<br/>
                            Q1: ${q1.toFixed(3)}<br/>
                            中位: <b>${q2.toFixed(3)}</b><br/>
                            Q3: ${q3.toFixed(3)}<br/>
                            最大: ${max.toFixed(3)}<br/>
                            样本: ${n} 家`;
                    } else {
                        return `<b>${p.seriesName}</b><br/>健康度: ${p.value[1].toFixed(3)}`;
                    }
                }
            },
            legend: {
                top: 5,
                data: typeOrder.map(t => typeShort[t]),
                textStyle: { color: "#a0a8be", fontSize: 11 }
            },
            xAxis: {
                type: "category",
                data: typeOrder.map(t => typeShort[t]),
                axisLabel: { color: "#a0a8be", fontSize: 11 },
                name: "企业类型",
                nameLocation: "middle",
                nameGap: 32,
                nameTextStyle: { color: "#a0a8be" }
            },
            yAxis: {
                type: "value", name: "健康度", min: 0, max: 1,
                nameTextStyle: { color: "#a0a8be" }
            },
            series: [
                {
                    name: "box",
                    type: "boxplot",
                    data: boxData,
                    itemStyle: {
                        color: "#4f8cff",
                        borderColor: "#6dd5ed",
                        borderWidth: 1.5
                    }
                },
                {
                    name: "outliers",
                    type: "scatter",
                    data: scatterByType.flatMap(s => s.data),
                    symbolSize: 5,
                    itemStyle: { color: "#4f8cff", opacity: 0.6 }
                }
            ]
        });
    }

    // 5. 跳槽类型与时序
    function renderTransitionType() {
        const c = Utils.initChart("chart-q3-transitiontype");
        if (!c) return;
        charts.push(c);

        const jt = dataStore.jobTransitions;
        const types = [...new Set(jt.map(d => d.transitionType))];

        const data = types.map(t => ({
            name: t,
            value: jt.filter(d => d.transitionType === t).length
        }));

        c.setOption({
            tooltip: { trigger: "item",
                formatter: (p) => `<b>${p.name}</b><br/>次数: ${p.value}<br/>占比: ${(p.percent).toFixed(1)}%` },
            legend: { bottom: 0, textStyle: { color: "#a0a8be" } },
            series: [{
                type: "pie", radius: ["40%", "65%"],
                data: data,
                label: { color: "#e8ecf5", formatter: "{b}\n{c}次" },
                itemStyle: {
                    color: (params) => {
                        const c = {
                            "job_change": "#4f8cff",
                            "same_employer": "#a78bfa",
                            "employment": "#4ade80",
                            "unemployment": "#f87171"
                        };
                        return c[params.name] || "#6b7290";
                    },
                    borderColor: "#1a2540", borderWidth: 2
                }
            }]
        });
    }

    // 6. 跳槽时间分布
    function renderTransitionTime() {
        const c = Utils.initChart("chart-q3-transitiontime");
        if (!c) return;
        charts.push(c);

        const jt = dataStore.jobTransitions;
        // 按月统计
        const monthCounts = {};
        jt.forEach(d => {
            const m = d.date.substring(0, 7);
            monthCounts[m] = (monthCounts[m] || 0) + 1;
        });
        const months = Object.keys(monthCounts).sort();
        const counts = months.map(m => monthCounts[m]);

        c.setOption({
            grid: { top: 40, bottom: 50, left: 60, right: 30 },
            tooltip: { trigger: "axis" },
            xAxis: { type: "category", data: months, axisLabel: { rotate: 30, color: "#a0a8be" } },
            yAxis: { type: "value", name: "跳槽次数" },
            series: [{
                type: "bar",
                data: counts,
                itemStyle: {
                    color: (params) => {
                        const max = Math.max(...counts);
                        const ratio = params.value / max;
                        if (ratio > 0.7) return "#f87171";
                        if (ratio > 0.4) return "#fbbf24";
                        return "#4f8cff";
                    },
                    borderRadius: [4, 4, 0, 0]
                },
                label: { show: true, position: "top", color: "#a0a8be", fontSize: 10 },
                markArea: {
                    silent: true,
                    itemStyle: { color: "rgba(248, 113, 113, 0.1)" },
                    data: [[
                        { xAxis: months[0] },
                        { xAxis: months[2] }
                    ]]
                }
            }]
        });
    }

    // 7. 结论
    function renderInsights() {
        const ts = dataStore.transitionSummary;
        const em = dataStore.emMonthly;

        // 流动类型对 (按人次)
        const pairCount = {};
        dataStore.flowEdges.forEach(e => {
            const f = dataStore.employers.find(x => x.employerId === e.fromEmployerId);
            const t = dataStore.employers.find(x => x.employerId === e.toEmployerId);
            if (!f || !t) return;
            const k = `${f.businessType}->${t.businessType}`;
            pairCount[k] = (pairCount[k] || 0) + e.count;
        });
        const pairSorted = Object.entries(pairCount).sort((a, b) => b[1] - a[1]);
        const totalFlowCount = pairSorted.reduce((s, [, c]) => s + c, 0);
        const topPair = pairSorted[0];
        const secondPair = pairSorted[1];

        // 大型稳定企业 流动率统计
        const stableEmps = aggregateByEmployer(em).filter(x => x.businessType === "大型稳定企业");
        const stableTurnRates = stableEmps.map(x => x.avgTurnover * 100);
        const stableAvg = stableTurnRates.reduce((s, x) => s + x, 0) / stableTurnRates.length;
        const stableZero = stableTurnRates.filter(x => x === 0).length;

        // 健康度 Top & Bottom
        const healthRank = aggregateByEmployer(em);
        const topHealth = [...healthRank].sort((a, b) => b.avgHealth - a.avgHealth)[0];
        const bottomHealth = [...healthRank].sort((a, b) => a.avgHealth - b.avgHealth)[0];

        // 健康度 Top 5 / Bottom 5：用于第 4 条"健康度与流动性负相关"
        const top5 = [...healthRank].sort((a, b) => b.avgHealth - a.avgHealth).slice(0, 5);
        const bot5 = [...healthRank].sort((a, b) => a.avgHealth - b.avgHealth).slice(0, 5);
        const top5AvgT = (top5.reduce((s, x) => s + x.avgTurnover, 0) / top5.length) * 100;
        const bot5AvgT = (bot5.reduce((s, x) => s + x.avgTurnover, 0) / bot5.length) * 100;
        const top5Zero = top5.filter(x => x.avgTurnover === 0).length;
        const topBotRatio = (bot5AvgT / Math.max(top5AvgT, 0.01));

        // 跨企业 vs 同企业
        const jobChange = ts.byType["job_change"] || 0;
        const sameEmp = ts.byType["same_employer"] || 0;
        const jobChangePct = ts.totalTransitions ? (jobChange / ts.totalTransitions * 100) : 0;
        const sameEmpPct = ts.totalTransitions ? (sameEmp / ts.totalTransitions * 100) : 0;

        // 峰值月 (与 ECharts 显示一致)
        const monthFlow = {};
        dataStore.jobTransitions.forEach(j => {
            const m = j.date.substring(0, 7);
            monthFlow[m] = (monthFlow[m] || 0) + 1;
        });
        const monthSorted = Object.entries(monthFlow).sort((a, b) => b[1] - a[1]);
        const peakMonth = monthSorted[0];
        const peakShare = (peakMonth[1] / ts.totalTransitions * 100);

        // 各类型企业健康度分位数 (用于箱线图分析)
        const typeOrder = ["大型稳定企业", "高薪高学历型企业", "一般企业", "劳动力密集型企业", "高风险企业"];
        const typeShort = {
            "大型稳定企业": "大型稳定",
            "高薪高学历型企业": "高薪高学历",
            "一般企业": "一般",
            "劳动力密集型企业": "劳密",
            "高风险企业": "高风险"
        };
        const healthByType = {};
        healthRank.forEach(h => {
            if (!healthByType[h.businessType]) healthByType[h.businessType] = [];
            healthByType[h.businessType].push(h.avgHealth);
        });
        const boxStats = {};
        typeOrder.forEach(t => {
            const vals = (healthByType[t] || []).slice().sort((a, b) => a - b);
            if (vals.length === 0) return;
            const n = vals.length;
            const median = n % 2 === 0 ? (vals[n/2-1] + vals[n/2]) / 2 : vals[Math.floor(n/2)];
            const q1 = vals[Math.floor(n * 0.25)];
            const q3 = vals[Math.floor(n * 0.75)];
            boxStats[t] = {
                n, min: vals[0], q1, median, q3, max: vals[n-1],
                iqr: q3 - q1,
                mean: vals.reduce((s, x) => s + x, 0) / n
            };
        });

        const insights = [
            // 1. 各类雇主的健康状况（基于 5 类企业健康度箱线图）
            `<b>各类雇主的健康状况</b>（基于 5 类企业健康度箱线图）：<br/>
            &nbsp;&nbsp;• <b>健康梯队</b>（中位 ≥ 0.49）：<b>大型稳定企业</b>（${boxStats["大型稳定企业"].n} 家, 中位 <b>${boxStats["大型稳定企业"].median.toFixed(3)}</b>）+ <b>高薪高学历型企业</b>（${boxStats["高薪高学历型企业"].n} 家, 中位 <b>${boxStats["高薪高学历型企业"].median.toFixed(3)}</b>）；<br/>
            &nbsp;&nbsp;• <b>中间梯队</b>（中位 0.42~0.45）：<b>一般企业</b>（${boxStats["一般企业"].n} 家, 中位 <b>${boxStats["一般企业"].median.toFixed(3)}</b>）+ <b>劳动力密集型企业</b>（${boxStats["劳动力密集型企业"].n} 家, 中位 <b>${boxStats["劳动力密集型企业"].median.toFixed(3)}</b>）；<br/>
            &nbsp;&nbsp;• <b>风险梯队</b>（中位 < 0.40）：<b>高风险企业</b>（${boxStats["高风险企业"].n} 家, 中位 <b>${boxStats["高风险企业"].median.toFixed(3)}</b>）；<br/>
            &nbsp;&nbsp;• <b>梯队间差距</b>：<b>大型稳定</b> 与 <b>高风险</b> 中位差 <b>${((boxStats["大型稳定企业"].median - boxStats["高风险企业"].median) * 100).toFixed(1)} pp</b>，与 <b>劳动力密集</b> 中位差 <b>${((boxStats["大型稳定企业"].median - boxStats["劳动力密集型企业"].median) * 100).toFixed(1)} pp</b>；<br/>
            &nbsp;&nbsp;• <b>箱体紧凑度</b>：<b>大型稳定企业</b> IQR <b>${(boxStats["大型稳定企业"].iqr * 100).toFixed(1)} pp</b>（箱体最紧凑, 健康水平最一致）+ <b>一般企业</b> IQR <b>${(boxStats["一般企业"].iqr * 100).toFixed(1)} pp</b>（箱体最宽, 内部分化最严重）。`,

            // 2. 健康度与流动性负相关（Top 5 vs Bottom 5 平均流动率）
            `<b>健康度与流动性负相关</b>：<b class="highlight">流动性越小，健康度越高</b>。<br/>
            &nbsp;&nbsp;• 健康度 <b>Top 5</b> 平均流动率仅 <b>${top5AvgT.toFixed(2)}%</b>，其中 <b>${top5Zero}</b> 家在 14 个月窗口内完全无人员流动；<br/>
            &nbsp;&nbsp;• 健康度 <b>Bottom 5</b> 平均流动率高达 <b>${bot5AvgT.toFixed(1)}%</b>，最高者 <b>E835</b> 流动率达 <b>400%</b>，与 Top 5 相差约 <b>${topBotRatio.toFixed(0)} 倍</b>。`,

            // 3. 健康度冠军与垫底
            `<b>健康度冠军与垫底</b>：<br/>
            &nbsp;&nbsp;• <b class="highlight">健康度冠军 E${topHealth.employerId}</b>（${topHealth.businessType}），健康度 <b>${topHealth.avgHealth.toFixed(3)}</b>、平均员工 <b>${topHealth.avgEmployees.toFixed(1)} 人</b>、流动率 <b>${(topHealth.avgTurnover*100).toFixed(1)}%</b>；<br/>
            &nbsp;&nbsp;• <b class="highlight">健康度垫底 E${bottomHealth.employerId}</b>（${bottomHealth.businessType}），健康度 <b>${bottomHealth.avgHealth.toFixed(3)}</b>、平均员工 <b>${bottomHealth.avgEmployees.toFixed(1)} 人</b>、流动率 <b>${(bottomHealth.avgTurnover*100).toFixed(1)}%</b>。`,

            // 4. 人才流动结构
            `<b>人才流动结构</b>：主要流向为 <b>${topPair[0]}</b>，共 <b>${topPair[1]}</b> 人次（占 ${(topPair[1]/totalFlowCount*100).toFixed(1)}%）；次要流向为 <b>${secondPair[0]}</b>，<b>${secondPair[1]}</b> 人次（占 ${(secondPair[1]/totalFlowCount*100).toFixed(1)}%）。大型稳定企业构成低流动圈层，<b>${stableEmps.length}</b> 家平均流动率仅 <b>${stableAvg.toFixed(2)}%</b>，其中 <b>${stableZero}</b> 家在 14 个月窗口内完全无人员流动。`,

            // 5. 跳槽高度集中于初始化阶段 + 跨企业为主
            `<b>跳槽高度集中于初始化阶段，且以跨企业为主</b>：${peakMonth[0]} 月单月出现 <b class="highlight">${peakMonth[1]}</b> 次跳槽（占全样本 <b class="highlight">${peakShare.toFixed(0)}%</b>），其中 <b>${jobChange}</b> 次（<b>${jobChangePct.toFixed(1)}%</b>）为跨企业跳槽，仅 <b>${sameEmp}</b> 次为同企业换岗（<b>${sameEmpPct.toFixed(1)}%</b>）。地图与桑基图所呈现的应为 <b>启动期岗位重分配快照</b>，样本中 <b class="highlight">几乎不存在失业/再就业转换</b>。`,

            // 6. 空间混合性
            `<b>空间混合性</b>：不同企业在地图上的分布存在较强的 <b class="highlight">混合性</b>，区位<b class="highlight">并非</b>解释就业流动与企业状态差异的 <b>首要因素</b>。`,

            // 7. Q3 结论
            `<b>Q3 结论</b>：<br/>
            &nbsp;&nbsp;• <b>各类雇主的健康状况</b>：基于 5 类企业健康度箱线图（中位由高到低），<b>大型稳定企业</b>（中位 <b>${boxStats["大型稳定企业"].median.toFixed(3)}</b>）+ <b>高薪高学历型企业</b>（中位 <b>${boxStats["高薪高学历型企业"].median.toFixed(3)}</b>）构成 <b class="highlight">健康梯队</b>；<b>劳动力密集型企业</b>（中位 <b>${boxStats["劳动力密集型企业"].median.toFixed(3)}</b>）+ <b>高风险企业</b>（中位 <b>${boxStats["高风险企业"].median.toFixed(3)}</b>）构成 <b class="highlight">风险梯队</b>；<b>一般企业</b>居中（中位 <b>${boxStats["一般企业"].median.toFixed(3)}</b>, IQR <b>${(boxStats["一般企业"].iqr * 100).toFixed(1)} pp</b>, <b>内部分化最严重</b>）。<b class="highlight">健康状况与人员流动性之间存在显著关联</b>——大型稳定 + 高薪高学历型企业健康度更高、员工更稳定、流动率更低（0~1%）；高风险、劳密与部分一般企业健康度偏低、流动率偏高。<br/>
            &nbsp;&nbsp;• <b>就业模式</b>：人才流动主要发生在 <b>一般企业之间</b>，并整体呈现 <b>从高风险企业等不稳定企业流向相对更稳定企业</b> 的趋势，说明岗位正在向更稳定的企业部门集中；样本中 <b class="highlight">几乎不存在失业/再就业转换</b>。<br/>
            &nbsp;&nbsp;• <b>空间分布</b>：<b>不同繁荣度的企业</b>在地图上的分布存在较强的 <b class="highlight">混合性</b>，因此 <b>区位并非解释就业流动和企业状态差异的首要因素</b>。`,
        ];

        const html = insights.map((t, i) => `
            <div class="insight-item">
                <div class="num">${i+1}</div>
                <div class="text">${t}</div>
            </div>
        `).join("");
        document.getElementById("q3-insights").innerHTML = html;
    }

    function aggregateByEmployer(em) {
        const groups = {};
        em.forEach(d => {
            if (!groups[d.employerId]) {
                groups[d.employerId] = { employerId: d.employerId, avgHealth: 0, avgTurnover: 0, avgEmployees: 0, count: 0 };
            }
            const g = groups[d.employerId];
            g.avgHealth += d.healthScore;
            g.avgTurnover += d.turnoverRate;
            g.avgEmployees += d.avgEmployees;
            g.count++;
        });
        const empMap = new Map(dataStore.employers.map(e => [e.employerId, e]));
        return Object.values(groups).map(g => {
            g.avgHealth /= g.count;
            g.avgTurnover /= g.count;
            g.avgEmployees /= g.count;
            g.businessType = empMap.get(g.employerId) ? empMap.get(g.employerId).businessType : "一般企业";
            return g;
        });
    }

    return { render };
})();
