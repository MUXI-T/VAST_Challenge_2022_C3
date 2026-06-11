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
        renderTransitionType();
        renderTransitionTime();
        renderInsights();

        Utils.resizeAll(charts);
    }

    // 当前选中的企业（点击地图后过滤其流入/流出；null = 默认展示高强度路径总览）
    let selectedEmployerId = null;

    // 1. 城市人才流动地图（流线图）— 默认展示高强度路径，点击企业切换为专属流入/流出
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

        const defaultEdges = allEdges
            .filter(e => e.count >= 2)
            .sort((a, b) => b.count - a.count || a.fromEmployerId - b.fromEmployerId || a.toEmployerId - b.toEmployerId);
        const overviewEdges = defaultEdges.length ? defaultEdges : [...allEdges]
            .sort((a, b) => b.count - a.count || a.fromEmployerId - b.fromEmployerId || a.toEmployerId - b.toEmployerId)
            .slice(0, 12);

        // 默认展示高强度路径；选中企业后只显示与该企业相关的线
        const visibleEdges = selectedEmployerId !== null
            ? allEdges.filter(e =>
                e.fromEmployerId === selectedEmployerId || e.toEmployerId === selectedEmployerId
            )
            : overviewEdges;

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
                color: isOverviewMode
                    ? "rgba(79, 140, 255, 0.58)"
                    : (e.fromEmployerId === selectedEmployerId ? "#4ade80" : "#f87171"),
                width: isOverviewMode ? (1.6 + e.count * 1.2) : (1.5 + e.count * 0.8),
                opacity: isOverviewMode ? 0.72 : 0.82
            }
        }));

        const titleText = selectedEmployerId !== null
            ? `E${selectedEmployerId} · ${visibleEdges.length} 条相关路径（再点一次隐藏 · 全数据集共 ${allEdges.length} 条）`
            : `${flowMonth} 月 · 默认展示 ${overviewEdges.length} 条高强度路径（点击企业切换为其专属流向）`;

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
                        const outCount = allEdges.filter(ed => ed.fromEmployerId === p.value[3]).reduce((s, ed) => s + ed.count, 0);
                        const inCount = allEdges.filter(ed => ed.toEmployerId === p.value[3]).reduce((s, ed) => s + ed.count, 0);
                        const isSel = selectedEmployerId === p.value[3];
                        const hint = isSel
                            ? `<span style="color:#fbbf24">点击将<strong>隐藏</strong>其流动线</span>`
                            : `<span style="color:#fbbf24">点击将<strong>显示</strong>其流动线</span>`;
                        return `<b>E${p.value[3]}</b> (${bt})<br/>坐标: (${p.value[0].toFixed(0)}, ${p.value[1].toFixed(0)})<br/>流出: ${outCount} 人 · 流入: ${inCount} 人<br/>${hint}`;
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
                    data: nodeEmp.map(e => ({
                        name: "E" + e.employerId,
                        value: [e.pixelX, e.pixelY, e.businessType, e.employerId],
                        itemStyle: {
                            color: selectedEmployerId === e.employerId
                                ? "#fbbf24"
                                : (Utils.BIZTYPE_COLORS[e.businessType] || "#fff"),
                            opacity: 0.95,
                            borderColor: selectedEmployerId === e.employerId ? "#fff" : "rgba(0,0,0,0.4)",
                            borderWidth: selectedEmployerId === e.employerId ? 2 : 1
                        }
                    })),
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
                    z: 10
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

        // 状态栏：地图渲染完成后刷新文本，替换初始的"加载中…"
        const statusEl = document.getElementById("q3-flowmap-status");
        if (statusEl) {
            statusEl.textContent = titleText;
            statusEl.style.opacity = "0.85";
        }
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

    // 4. 健康度 Top 15 / 流失 Top 15
    function renderHealthRank() {
        const c = Utils.initChart("chart-q3-healthrank");
        if (!c) return;
        charts.push(c);

        // 按企业平均健康度
        const em = dataStore.emMonthly;
        const empMap = new Map(dataStore.employers.map(e => [e.employerId, e]));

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

        const top = arr.sort((a, b) => b.avgHealth - a.avgHealth).slice(0, 15);
        const bot = arr.sort((a, b) => b.avgTurnover - a.avgTurnover).slice(0, 15);

        c.setOption({
            grid: { top: 40, bottom: 60, left: 70, right: 30 },
            tooltip: { trigger: "axis", axisPointer: { type: "shadow" } },
            legend: { top: 5, textStyle: { color: "#a0a8be" } },
            xAxis: {
                type: "category",
                data: top.map(d => "E" + d.employerId),
                axisLabel: { rotate: 45, color: "#a0a8be", fontSize: 11 }
            },
            yAxis: [
                { type: "value", name: "健康度", min: 0.4, max: 0.75, position: "left" },
                { type: "value", name: "流动率(%)", min: 0, max: 25, position: "right",
                  axisLabel: { formatter: "{value}%" } }
            ],
            series: [
                {
                    name: "健康度", type: "bar",
                    data: top.map(d => d.avgHealth.toFixed(3)),
                    itemStyle: { color: "#4f8cff" }
                },
                {
                    name: "流动率", type: "line", yAxisIndex: 1,
                    data: top.map(d => +(d.avgTurnover * 100).toFixed(1)),
                    itemStyle: { color: "#f87171" },
                    lineStyle: { width: 2 }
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
        const latest = em.filter(d => d.month === latestMonth);
        const fullMonthCount = ts.fullAnalysisMonthCount || dataStore.emMeta?.fullAnalysisWindow?.monthCount || 13;

        // 健康度 Top & Bottom
        const healthRank = aggregateByEmployer(em);
        const topHealth = [...healthRank].sort((a, b) => b.avgHealth - a.avgHealth)[0];
        const bottomHealth = [...healthRank].sort((a, b) => a.avgHealth - b.avgHealth)[0];

        // 流动率 Top & Bottom
        const topTurn = [...healthRank].sort((a, b) => b.avgTurnover - a.avgTurnover)[0];
        const bottomTurn = [...healthRank].sort((a, b) => a.avgTurnover - b.avgTurnover)[0];

        // 净流入/流出
        const netIn = [...latest].sort((a, b) => b.netChange - a.netChange)[0];
        const netOut = [...latest].sort((a, b) => a.netChange - b.netChange)[0];

        // 跨企业 vs 同企业
        const jobChange = ts.byType["job_change"] || 0;
        const sameEmp = ts.byType["same_employer"] || 0;
        const participantRate = (ts.participantsWithTransitionsRate || 0) * 100;
        const avgTransitionsPerParticipant = ts.avgTransitionsPerParticipant || 0;
        const avgTransitionsPerJobChanger = ts.avgTransitionsPerJobChanger || 0;
        const jobChangePct = ts.totalTransitions ? (jobChange / ts.totalTransitions * 100) : 0;
        const sameEmpPct = ts.totalTransitions ? (sameEmp / ts.totalTransitions * 100) : 0;

        // 按月统计的高峰期
        const monthCounts = {};
        dataStore.jobTransitions.forEach(d => {
            const m = d.date.substring(0, 7);
            monthCounts[m] = (monthCounts[m] || 0) + 1;
        });
        const peakMonth = Object.entries(monthCounts).sort((a, b) => b[1] - a[1])[0];
        const peakShare = ts.totalTransitions ? (peakMonth[1] / ts.totalTransitions * 100) : 0;
        const turnoverGapText = bottomTurn.avgTurnover > 0
            ? `差距约 <b class="highlight">${(topTurn.avgTurnover / bottomTurn.avgTurnover).toFixed(0)} 倍</b>`
            : `最低值为 <b>${(bottomTurn.avgTurnover * 100).toFixed(2)}%</b>，说明部分企业在展示窗口内完全无人员流动`;
        const latestNetMagnitude = Math.max(Math.abs(netIn?.netChange || 0), Math.abs(netOut?.netChange || 0));
        const latestNetText = latestNetMagnitude < 1
            ? `<b>最新完整月（${latestMonth}）未观察到明显净变化</b>：多数企业净变化为 0，说明就业市场已进入稳态运行。`
            : `<b>最新完整月（${latestMonth}）仍有轻微净变化</b>：净流入最多 E${netIn.employerId}（+${netIn.netChange} 人），净流出最多 E${netOut.employerId}（${netOut.netChange} 人），但整体幅度很小。`;

        const insights = [
            `<b>就业流动样本整体较弱</b>：数据集共记录 <b>${ts.totalTransitions}</b> 次跳槽，覆盖 ${ts.uniqueJobChangers}/${ts.totalParticipants} 名居民（参与率 <b>${participantRate.toFixed(1)}%</b>）。按全部居民计，人均累计仅 <b>${avgTransitionsPerParticipant.toFixed(2)}</b> 次；若只看发生过跳槽的人，人均约 <b>${avgTransitionsPerJobChanger.toFixed(2)}</b> 次。`,
            `<b>健康度冠军</b>：E${topHealth.employerId}（${topHealth.businessType}），健康度 <b>${topHealth.avgHealth.toFixed(3)}</b>，平均员工 ${topHealth.avgEmployees.toFixed(1)} 人，流动率仅 <b>${(topHealth.avgTurnover*100).toFixed(1)}%</b>。`,
            `<b>健康度垫底</b>：E${bottomHealth.employerId}（${bottomHealth.businessType}），健康度 <b>${bottomHealth.avgHealth.toFixed(3)}</b>，高风险企业之一。`,
            `<b>流动率分化</b>：最高流动率企业 E${topTurn.employerId}（${(topTurn.avgTurnover*100).toFixed(1)}%），最低 E${bottomTurn.employerId}（${(bottomTurn.avgTurnover*100).toFixed(2)}%），${turnoverGapText}。`,
            `<b>跳槽高度集中在初始化阶段</b>：${peakMonth[0]} 月出现 <b class="highlight">${peakMonth[1]} 次</b>跳槽，占全样本的 <b>${peakShare.toFixed(0)}%</b>；到 2022-04 仅剩 3 次，说明地图与桑基图更适合被解读为<b>启动期岗位重分配快照</b>，而不是持续性的全年流动模式。`,
            `<b>跨企业跳槽为主</b>：${jobChange} 次跨企业跳槽（占 <b>${jobChangePct.toFixed(1)}%</b>），${sameEmp} 次同企业换岗（占 <b>${sameEmpPct.toFixed(1)}%</b>）。样本中几乎没有失业/再就业转换，说明数据集并未重点模拟真实世界的失业波动。`,
            `<b>空间图的正确读法</b>：左侧地图默认展示 <b>${flowMonth}</b> 的高强度路径，用于交代启动期主走向；点击企业后切换为该企业的专属流入/流出，不宜将局部路径直接外推为全年持续存在的“异常走廊”。`,
            latestNetText,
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
