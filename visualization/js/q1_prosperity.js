/* ============================================
   Q1 · 企业繁荣与衰退可视化模块
   ============================================ */

const Q1Prosperity = (() => {
    let charts = [];
    let dataStore = null;
    let selectedEmployerId = null;

    // 当前选中的月份：默认从数据元信息中动态解析（最新展示月）；仅在元信息缺失时退化为 null
    let currentMonth = null;

    async function render(data) {
        dataStore = data;
        charts = [];
        // 优先从元信息取展示窗口末月；否则从 months 数组末尾取；再否则取数据实际出现的最大月
        const metaMonth = data.emMeta?.displayWindow?.end
            || data.emMeta?.months?.slice(-1)[0]
            || null;
        if (metaMonth) {
            currentMonth = metaMonth;
        } else {
            // 数据驱动兜底：取 employer_monthly 中实际出现的最大月
            const monthsInData = [...new Set((data.emMonthly || []).map(d => d.month))].sort();
            currentMonth = monthsInData.length ? monthsInData[monthsInData.length - 1] : currentMonth;
        }

        const theme = Utils.getCommonTheme();
        echarts.registerTheme("mc3", theme);

        // 默认选中繁荣度第一的企业
        const topEmp = data.topProsperity[0];
        selectedEmployerId = topEmp.employerId;

        renderTopChart();
        renderBottomChart();
        renderQuadrantChart();
        renderBizTypeChart();
        renderMapChart();
        renderRadarChart();
        renderInsights();
        renderBizTypeLegend("legend-q1-top");
        renderBizTypeLegend("legend-q1-bottom");

        Utils.resizeAll(charts);
    }

    // 渲染柱状图上方的 HTML 图例（5 类企业）
    function renderBizTypeLegend(containerId) {
        const el = document.getElementById(containerId);
        if (!el) return;
        el.innerHTML = Object.keys(Utils.BIZTYPE_COLORS)
            .map(name => `<span class="lg-item"><span class="lg-swatch" style="background:${Utils.BIZTYPE_COLORS[name]}"></span>${name}</span>`)
            .join("");
    }

    // 1. 繁荣度 Top 15
    function renderTopChart() {
        const c = Utils.initChart("chart-q1-top");
        if (!c) return;
        charts.push(c);

        const top = dataStore.topProsperity.slice(0, 15);
        const ids = top.map(d => "E" + d.employerId);
        const scores = top.map(d => d.avgProsperity);
        const bizTypes = top.map(d => d.businessType);
        const colors = bizTypes.map(t => Utils.BIZTYPE_COLORS[t] || Utils.COLORS.primary);

        c.setOption({
            grid: { top: 30, bottom: 60, left: 70, right: 30 },
            tooltip: {
                trigger: "axis",
                axisPointer: { type: "shadow" },
                formatter: (params) => {
                    const d = top[params[0].dataIndex];
                    return `<b>E${d.employerId}</b> (${d.businessType})<br/>
                        繁荣度: <b style="color:#4ade80">${d.avgProsperity.toFixed(3)}</b><br/>
                        健康度: ${d.avgHealth.toFixed(3)}<br/>
                        平均员工: ${d.avgEmployees.toFixed(1)} 人<br/>
                        时薪: ¥${d.avgHourlyRate.toFixed(2)}<br/>
                        流动率: ${(d.avgTurnover * 100).toFixed(1)}%`;
                }
            },
            xAxis: {
                type: "category",
                data: ids,
                axisLabel: { rotate: 45, color: "#a0a8be", fontSize: 11 }
            },
            yAxis: {
                type: "value",
                name: "繁荣度",
                min: 0.4,
                max: 0.75,
            },
            series: [{
                type: "bar",
                data: scores.map((s, i) => ({ value: s, itemStyle: { color: colors[i] } })),
                barWidth: "60%",
                label: {
                    show: true,
                    position: "top",
                    color: "#a0a8be",
                    fontSize: 10,
                    formatter: (p) => p.value.toFixed(3)
                },
                itemStyle: {
                    borderRadius: [4, 4, 0, 0]
                }
            }]
        });

        c.on("click", (params) => {
            const emp = top[params.dataIndex];
            selectedEmployerId = emp.employerId;
            renderRadarChart();
            renderMapChart();
        });
    }

    // 2. 衰退 Bottom 10
    function renderBottomChart() {
        const c = Utils.initChart("chart-q1-bottom");
        if (!c) return;
        charts.push(c);

        const bot = dataStore.bottomProsperity.slice(0, 10);
        const ids = bot.map(d => "E" + d.employerId);
        const scores = bot.map(d => d.avgProsperity);
        const bizTypes = bot.map(d => d.businessType);
        const colors = bizTypes.map(t => Utils.BIZTYPE_COLORS[t] || Utils.COLORS.primary);

        c.setOption({
            grid: { top: 30, bottom: 60, left: 70, right: 30 },
            tooltip: {
                trigger: "axis",
                axisPointer: { type: "shadow" },
                formatter: (params) => {
                    const d = bot[params[0].dataIndex];
                    return `<b>E${d.employerId}</b> (${d.businessType})<br/>
                        繁荣度: <b style="color:#f87171">${d.avgProsperity.toFixed(3)}</b><br/>
                        健康度: ${d.avgHealth.toFixed(3)}<br/>
                        平均员工: ${d.avgEmployees.toFixed(1)} 人<br/>
                        流动率: ${(d.avgTurnover * 100).toFixed(1)}%<br/>
                        时薪: ¥${d.avgHourlyRate.toFixed(2)}`;
                }
            },
            xAxis: {
                type: "category",
                data: ids,
                axisLabel: { rotate: 45, color: "#a0a8be", fontSize: 11 }
            },
            yAxis: { type: "value", name: "繁荣度", min: 0.15, max: 0.35 },
            series: [{
                type: "bar",
                data: scores.map((s, i) => ({ value: s, itemStyle: { color: colors[i] } })),
                barWidth: "60%",
                label: {
                    show: true, position: "top", color: "#a0a8be", fontSize: 10,
                    formatter: (p) => p.value.toFixed(3)
                },
                itemStyle: { borderRadius: [4, 4, 0, 0] }
            }]
        });

        c.on("click", (params) => {
            const emp = bot[params.dataIndex];
            selectedEmployerId = emp.employerId;
            renderRadarChart();
            renderMapChart();
        });
    }

    // 3. 象限图：繁荣度 vs 流动率
    function renderQuadrantChart() {
        const c = Utils.initChart("chart-q1-quadrant");
        if (!c) return;
        charts.push(c);

        // 按企业平均
        const employerSummary = aggregateByEmployer();

        // 把数据按 businessType 拆成多个 series，才能让图例显示对应颜色
        // 顺序按 BIZTYPE_COLORS 中定义的固定顺序排列，保证图例位置稳定
        const seriesByType = Object.keys(Utils.BIZTYPE_COLORS).map(type => ({
            type: "scatter",
            name: type,
            data: [],
            symbolSize: (val) => Math.max(8, Math.sqrt(val[2]) * 6),
            itemStyle: { color: Utils.BIZTYPE_COLORS[type], opacity: 0.75 },
            emphasis: { itemStyle: { borderColor: "#fff", borderWidth: 2, opacity: 1 } }
        }));
        const seriesIndex = new Map(Object.keys(Utils.BIZTYPE_COLORS).map((t, i) => [t, i]));
        employerSummary.forEach(d => {
            const idx = seriesIndex.has(d.businessType) ? seriesIndex.get(d.businessType) : 0;
            seriesByType[idx].data.push({
                name: "E" + d.employerId,
                value: [d.avgProsperity, d.avgTurnover * 100, d.avgEmployees, d.businessType]
            });
        });

        c.setOption({
            grid: { top: 60, bottom: 60, left: 60, right: 30 },
            tooltip: {
                trigger: "item",
                formatter: (p) => {
                    const v = p.value;
                    return `<b>${p.name}</b> (${v[3]})<br/>
                        繁荣度: ${v[0].toFixed(3)}<br/>
                        流动率: ${v[1].toFixed(1)}%<br/>
                        平均员工: ${v[2].toFixed(1)}`;
                }
            },
            legend: {
                top: 10,
                data: Object.keys(Utils.BIZTYPE_COLORS),
                textStyle: { color: "#a0a8be", fontSize: 11 },
                itemWidth: 14,
                itemHeight: 10,
                itemGap: 14
            },
            xAxis: {
                type: "value",
                name: "繁荣度",
                nameLocation: "middle",
                nameGap: 30,
                min: 0.15, max: 0.75,
                splitLine: { lineStyle: { color: "rgba(42, 54, 86, 0.3)" } }
            },
            yAxis: {
                type: "value",
                name: "流动率(%)",
                min: 0, max: 30,
            },
            series: seriesByType.concat([{
                // 单独一条 series 仅用于绘制 X 轴中位线
                type: "scatter",
                data: [],
                markLine: {
                    silent: true,
                    symbol: "none",
                    lineStyle: { color: "#4f8cff", type: "dashed" },
                    data: [
                        { xAxis: 0.45, label: { formatter: "繁荣度中位", color: "#4f8cff" } }
                    ]
                }
            }])
        });

        // 添加象限注释
        // X 轴：繁荣度（低→高 = 左→右）；Y 轴：流动率（低→高 = 下→上）
        // 因此 4 个象限的语义为：
        //   左上(低繁荣·高流动)= 衰退·高流动 ⚠️
        //   右上(高繁荣·高流动)= 繁荣·高流动 💎
        //   左下(低繁荣·低流动)= 衰退·稳定 😐
        //   右下(高繁荣·低流动)= 繁荣·稳定 ⭐
        c.setOption({
            graphic: [
                { type: "text", left: 80, top: 50,  style: { text: "⚠️ 衰退·高流动", fill: "#f87171", fontSize: 11 } },
                { type: "text", right: 100, top: 50,  style: { text: "💎 繁荣·高流动", fill: "#fbbf24", fontSize: 11 } },
                { type: "text", left: 80, bottom: 80, style: { text: "😐 衰退·稳定",   fill: "#6b7290", fontSize: 11 } },
                { type: "text", right: 100, bottom: 80, style: { text: "⭐ 繁荣·稳定",   fill: "#4ade80", fontSize: 11 } },
            ]
        });
    }

    // 4. 各类型企业繁荣度
    function renderBizTypeChart() {
        const c = Utils.initChart("chart-q1-biztype");
        if (!c) return;
        charts.push(c);

        const summary = aggregateByEmployer();
        const byType = {};
        summary.forEach(d => {
            if (!byType[d.businessType]) byType[d.businessType] = [];
            byType[d.businessType].push(d.avgProsperity);
        });

        const boxData = Object.entries(byType).map(([type, vals]) => {
            vals.sort((a, b) => a - b);
            const q1 = vals[Math.floor(vals.length * 0.25)];
            const q2 = vals[Math.floor(vals.length * 0.5)];
            const q3 = vals[Math.floor(vals.length * 0.75)];
            return [vals[0], q1, q2, q3, vals[vals.length - 1], type];
        });

        c.setOption({
            grid: { top: 30, bottom: 60, left: 60, right: 30 },
            tooltip: {
                trigger: "item",
                formatter: (p) => {
                    const [min, q1, q2, q3, max, type] = p.value;
                    return `<b>${type}</b><br/>
                        最小: ${min.toFixed(3)}<br/>
                        Q1: ${q1.toFixed(3)}<br/>
                        中位: <b>${q2.toFixed(3)}</b><br/>
                        Q3: ${q3.toFixed(3)}<br/>
                        最大: ${max.toFixed(3)}<br/>
                        样本: ${byType[type].length} 家`;
                }
            },
            xAxis: {
                type: "category",
                data: Object.keys(byType),
                axisLabel: { color: "#a0a8be", fontSize: 11, interval: 0, rotate: 15 }
            },
            yAxis: { type: "value", name: "繁荣度", min: 0.15 },
            series: [{
                type: "boxplot",
                data: boxData,
                itemStyle: { color: "#4f8cff", borderColor: "#6dd5ed" }
            }]
        });
    }

    // 5. 城市地图散点
    // 渲染城市繁荣度地图（SVG viewBox 方案，与 app 端同源）
    // - BaseMap.png 作为 <image> 进入 SVG，与散点共用 0~1076 × 0~1144 坐标系，浏览器统一缩放
    // - 散点由 <circle> 实现：点击触发 selectedEmployerId → 联动雷达与自身重渲染
    // - 选中态用 stroke 颜色 + 半径 +3 + 外圈虚线光环 表现
    function renderMapChart() {
        const dom = document.getElementById("chart-q1-map");
        if (!dom || !dataStore.mapBounds) return;

        const frame = Utils.getMapFrame(dataStore.mapBounds);
        const emData = dataStore.emMonthly.filter(d => d.month === currentMonth);
        const emMap = new Map(dataStore.employers.map(e => [e.employerId, e]));
        const anchorMap = Utils.createEmployerAnchorMap(
            dataStore.employers || [],
            dataStore.commercialBuildings || [],
            { minRadius: 2.5, maxRadius: 6.5 }
        );

        // 1) 注入 SVG 骨架（BaseMap 底图 + 商业建筑多边形高亮 + 散点层 + 流动线层）
        dom.innerHTML = Utils.createMapSvgSkeleton({
            id: "q1map",
            width: frame.width,
            height: frame.height,
            basemapUrl: "BaseMap.png",
            buildings: dataStore.commercialBuildings || [],
            buildingOptions: {
                fill: "rgba(56, 189, 248, 0.08)",
                stroke: "rgba(148, 163, 184, 0.28)",
                lineWidth: 0.7
            }
        });
        // 占位对象：让 main.js 收集的 charts 数组仍能被 resizeAll 安全调用
        charts.push({ isFake: true, resize() { /* SVG viewBox 自适应，无需 resize */ } });

        const dotsLayer = dom.querySelector("#q1map-dots");
        if (!dotsLayer) return;

        // 2) 画散点
        emData.forEach(d => {
            const emp = emMap.get(d.employerId);
            const anchor = Utils.getEmployerAnchor(anchorMap, emp);
            if (!emp || !anchor) return;
            const isSel = selectedEmployerId === d.employerId;
            const baseSize = Math.max(7, Math.sqrt(Math.max(1, d.avgEmployees || 0)) * 6);
            const r = isSel ? baseSize + 3 : baseSize;
            const prosperity = Number(d.prosperityScore);
            const fill = prosperity >= 0.55
                ? "#4ade80"
                : (prosperity >= 0.4 ? "#fbbf24" : "#f87171");
            const stroke = isSel ? "#fbbf24" : "rgba(255,255,255,0.85)";
            const strokeWidth = isSel ? 2.5 : 0.6;

            const c = document.createElementNS(Utils.SVG_NS, "circle");
            c.setAttribute("cx", anchor.x);
            c.setAttribute("cy", anchor.y);
            c.setAttribute("r", r);
            c.setAttribute("fill", fill);
            c.setAttribute("fill-opacity", "0.88");
            c.setAttribute("stroke", stroke);
            c.setAttribute("stroke-width", strokeWidth);
            c.setAttribute("data-eid", d.employerId);
            c.style.cursor = "pointer";
            c.style.transition = "r 0.15s ease, stroke-width 0.15s ease, stroke 0.15s ease";
            c.style.filter = "drop-shadow(0 0 3px rgba(0,0,0,0.55))";

            // ↓ 核心交互：点击散点 → 选中 → 联动雷达与本图重渲染
            c.addEventListener("click", () => {
                selectedEmployerId = (selectedEmployerId === d.employerId) ? null : d.employerId;
                renderRadarChart();   // 雷达保持 ECharts
                renderMapChart();     // SVG 自身按新 selectedEmployerId 重画
            });
            c.addEventListener("mouseenter", (e) => {
                const name = emp.name || "E" + d.employerId;
                const tipHtml = `<b>${name}</b> · E${d.employerId}<br/>` +
                    `员工规模: ${Utils.fmtNumber(d.avgEmployees)}<br/>` +
                    `繁荣度: ${prosperity.toFixed(2)} (${prosperity >= 0.55 ? "高" : prosperity >= 0.4 ? "中" : "低"})<br/>` +
                    `工资中位: ${Utils.fmtCurrency(d.medianWage || 0)}<br/>` +
                    `类型: ${emp.businessType || "-"}<br/>` +
                    `<span style="color:#9ca3af">点击联动雷达图</span>`;
                Utils.showMapTooltip(tipHtml, e);
            });
            c.addEventListener("mousemove", Utils.moveMapTooltip);
            c.addEventListener("mouseleave", Utils.hideMapTooltip);
            dotsLayer.appendChild(c);
        });

        // 3) 选中态外圈（虚线光环），与 app 端高亮策略一致
        if (selectedEmployerId !== null) {
            const selEmp = emMap.get(selectedEmployerId);
            const selAnchor = Utils.getEmployerAnchor(anchorMap, selEmp);
            if (selEmp && selAnchor) {
                const halo = document.createElementNS(Utils.SVG_NS, "circle");
                halo.setAttribute("cx", selAnchor.x);
                halo.setAttribute("cy", selAnchor.y);
                halo.setAttribute("r", 22);
                halo.setAttribute("fill", "none");
                halo.setAttribute("stroke", "#fbbf24");
                halo.setAttribute("stroke-width", "1.5");
                halo.setAttribute("stroke-dasharray", "4 3");
                halo.setAttribute("pointer-events", "none");
                halo.setAttribute("opacity", "0.7");
                dotsLayer.appendChild(halo);
            }
        }
    }

    // 6. 单企业六维雷达图
    function renderRadarChart() {
        const c = Utils.initChart("chart-q1-radar");
        if (!c) return;
        if (charts.indexOf(c) === -1) charts.push(c);

        const empId = selectedEmployerId;
        const emp = dataStore.employers.find(e => e.employerId === empId);
        const radarData = dataStore.radar.filter(d => d.employerId === empId);

        if (!radarData.length) return;

        // 取该企业近三个月的雷达数据
        const recent = radarData.slice(-3);

        const indicator = [
            { name: "岗位规模", max: 1 },
            { name: "员工规模", max: 1 },
            { name: "工资水平", max: 1 },
            { name: "岗位质量", max: 1 },
            { name: "增长能力", max: 1 },
            { name: "稳定性", max: 1 },
        ];

        // 计算该企业各维度在全市的分位
        const allRadars = dataStore.radar;
        const percentiles = indicator.map((_, idx) => {
            const key = ["jobScaleScore", "employeeScaleScore", "wageScore",
                         "educationScore", "growthScore", "stabilityScore"][idx];
            const allVals = allRadars.map(d => d[key]).sort((a, b) => a - b);
            const empVal = recent.reduce((s, d) => s + d[key], 0) / recent.length;
            const pos = allVals.findIndex(v => v >= empVal);
            return pos / allVals.length;
        });

        const seriesData = [
            {
                name: "近三月均值",
                value: [
                    recent.reduce((s, d) => s + d.jobScaleScore, 0) / recent.length,
                    recent.reduce((s, d) => s + d.employeeScaleScore, 0) / recent.length,
                    recent.reduce((s, d) => s + d.wageScore, 0) / recent.length,
                    recent.reduce((s, d) => s + d.educationScore, 0) / recent.length,
                    recent.reduce((s, d) => s + d.growthScore, 0) / recent.length,
                    recent.reduce((s, d) => s + d.stabilityScore, 0) / recent.length,
                ],
                itemStyle: { color: "#4f8cff" }
            },
            {
                name: "全市分位",
                value: percentiles,
                itemStyle: { color: "#fbbf24" }
            }
        ];

        c.setOption({
            title: {
                text: `E${empId} - ${emp ? emp.businessType : ""}`,
                left: "center",
                top: 5,
                textStyle: { fontSize: 14, color: "#e8ecf5" }
            },
            grid: { top: 50, bottom: 30 },
            legend: {
                bottom: 0,
                data: ["近三月均值", "全市分位"],
                textStyle: { color: "#a0a8be" }
            },
            tooltip: {},
            radar: {
                indicator: indicator,
                radius: "60%",
                center: ["50%", "52%"],
                splitNumber: 4,
                axisName: { color: "#a0a8be", fontSize: 11 },
                splitLine: { lineStyle: { color: "rgba(42, 54, 86, 0.5)" } },
                splitArea: { areaStyle: { color: ["rgba(79, 140, 255, 0.02)", "rgba(79, 140, 255, 0.05)"] } },
                axisLine: { lineStyle: { color: "#2a3656" } },
            },
            series: [{
                type: "radar",
                data: seriesData,
                areaStyle: { opacity: 0.2 }
            }]
        });
    }

    // 7. 结论列表
    function renderInsights() {
        const top5 = dataStore.topProsperity.slice(0, 5);
        const bot5 = dataStore.bottomProsperity.slice(0, 5);
        const top1 = top5[0];
        const bot1 = bot5[0];

        // Top5 / Bottom5 平均员工 + 时薪
        const top5AvgEmp = (top5.reduce((s, x) => s + x.avgEmployees, 0) / 5);
        const top5AvgWage = (top5.reduce((s, x) => s + x.avgHourlyRate, 0) / 5);
        const bot5AvgEmp = (bot5.reduce((s, x) => s + x.avgEmployees, 0) / 5);
        const bot5AvgWage = (bot5.reduce((s, x) => s + x.avgHourlyRate, 0) / 5);

        // 5 类企业数量（与象限/箱线图保持一致：使用 emMonthly 聚合后的 251 家）
        const summary = aggregateByEmployer();
        const typeCount = (t) => summary.filter(e => e.businessType === t).length;
        const stableCount = typeCount("大型稳定企业");
        const highWageCount = typeCount("高薪高学历型企业");
        const highRiskCount = typeCount("高风险企业");
        const laborCount = typeCount("劳动力密集型企业");
        const normalCount = typeCount("一般企业");

        // 整体繁荣度最高 / 最低
        const globalMax = dataStore.topProsperity[0].avgProsperity;
        const globalMin = dataStore.bottomProsperity[0].avgProsperity;

        const insights = [
            // 1. Top 5 / Bottom 5 极化（分行呈现，突出极化结论）
            `<b>Top 5 vs Bottom 5 极化</b><br/>
            &nbsp;&nbsp;• <b>Top 5</b>：平均 <b>${top5AvgEmp.toFixed(1)} 人</b>、时薪 ¥<b>${top5AvgWage.toFixed(2)}</b>，其中最高为 <b>E${top1.employerId}</b>（${top1.businessType}），繁荣度 <b>${top1.avgProsperity.toFixed(3)}</b>、员工 <b>${top1.avgEmployees.toFixed(1)} 人</b>、时薪 ¥<b>${top1.avgHourlyRate.toFixed(2)}</b>。<br/>
            &nbsp;&nbsp;• <b>Bottom 5</b>：平均 <b>${bot5AvgEmp.toFixed(1)} 人</b>、时薪 ¥<b>${bot5AvgWage.toFixed(2)}</b>，其中最低为 <b>E${bot1.employerId}</b>（${bot1.businessType}），繁荣度 <b>${bot1.avgProsperity.toFixed(3)}</b>、员工 <b>${bot1.avgEmployees.toFixed(1)} 人</b>、时薪 ¥<b>${bot1.avgHourlyRate.toFixed(2)}</b>。<br/>
            &nbsp;&nbsp;• <b class="highlight">结论：繁荣与困难企业极化显著，差距悬殊且高度集中在规模与工资上。</b>`,

            // 2. 类型分布 + 极值
            `<b>类型分布</b>：${normalCount} 家一般企业、${stableCount} 家大型稳定企业、${highWageCount} 家高薪高学历型企业、${laborCount} 家劳动力密集型企业、${highRiskCount} 家高风险企业；最高繁荣度 <b>${globalMax.toFixed(3)}</b>，最低繁荣度 <b>${globalMin.toFixed(3)}</b>，反映 Engagement 企业繁荣存在 <b class="highlight">明显两极分化</b>。`,

            // 3. 象限分析
            `<b>象限分析</b>：<br/>
            &nbsp;&nbsp;• <b class="highlight">高繁荣企业</b>主要分布在"高繁荣、低流动"区域；<br/>
            &nbsp;&nbsp;• <b>一般企业</b>繁荣度上下限差值很大，同时存在繁荣样本和挣扎样本，但多数仍为挣扎样本；<br/>
            &nbsp;&nbsp;• <b>高风险企业</b>整体繁荣度最低。`,

            // 4. 空间分化
            `<b>空间分化特征</b>：企业空间位置和企业的繁荣度没有显示的关联。`,

            // 5. Q1 结论
            `<b>Q1 结论</b>：繁荣度更高的企业主要为 <b>大型稳定企业</b> 与部分 <b>高薪高学历型企业</b>；而面临困境的企业则多为 <b>一般企业</b>、<b>劳动力密集型企业</b> 与 <b>高风险企业</b>。`,
        ];

        const html = insights.map((t, i) => `
            <div class="insight-item">
                <div class="num">${i+1}</div>
                <div class="text">${t}</div>
            </div>
        `).join("");
        document.getElementById("q1-insights").innerHTML = html;
    }

    function aggregateByEmployer() {
        // 按企业聚合
        const groups = {};
        dataStore.emMonthly.forEach(d => {
            if (!groups[d.employerId]) {
                groups[d.employerId] = {
                    employerId: d.employerId,
                    avgProsperity: 0, avgHealth: 0, avgEmployees: 0,
                    avgTurnover: 0, avgHourlyRate: 0, businessType: "",
                    count: 0
                };
            }
            const g = groups[d.employerId];
            g.avgProsperity += d.prosperityScore;
            g.avgHealth += d.healthScore;
            g.avgEmployees += d.avgEmployees;
            g.avgTurnover += d.turnoverRate;
            g.avgHourlyRate = d.avgHourlyRate; // 静态
            g.count += 1;
        });
        // 合并 businessType
        const empMap = new Map(dataStore.employers.map(e => [e.employerId, e]));
        Object.values(groups).forEach(g => {
            g.avgProsperity /= g.count;
            g.avgHealth /= g.count;
            g.avgEmployees /= g.count;
            g.avgTurnover /= g.count;
            const e = empMap.get(g.employerId);
            g.businessType = e ? e.businessType : "一般企业";
        });
        return Object.values(groups);
    }

    function computeMonthTrend(field) {
        const em = dataStore.emMonthly;
        const months = [...new Set(em.map(d => d.month))].sort();
        const window = Utils.getMonthWindow(dataStore.emMeta, months);
        const firstMonth = window.fullStart || months[0];
        const lastMonth = window.fullEnd || months[months.length - 1];
        const firstAvg = em.filter(d => d.month === firstMonth)
                          .reduce((s, d) => s + d[field], 0) /
                          em.filter(d => d.month === firstMonth).length;
        const lastAvg = em.filter(d => d.month === lastMonth)
                         .reduce((s, d) => s + d[field], 0) /
                         em.filter(d => d.month === lastMonth).length;
        return (lastAvg - firstAvg) / firstAvg;
    }

    return { render };
})();
