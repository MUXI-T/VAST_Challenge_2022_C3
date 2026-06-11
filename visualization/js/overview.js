/* ============================================
   城市总览模块
   ============================================ */

const Overview = (() => {
    let charts = [];
    let dataStore = null;

    async function render(data) {
        dataStore = data;
        charts = [];

        renderKPIs();
        renderTrend();
        renderBizType();
        renderInsights();

        Utils.resizeAll(charts);
    }

    function renderKPIs() {
        const o = dataStore.cityOverview;
        const d = dataStore.cityFinancial;
        const ts = dataStore.transitionSummary;
        const meta = dataStore.emMeta || {};
        const fullWindow = meta.fullAnalysisWindow || {};

        // 头部统计
        document.getElementById("stat-employers").textContent =
            meta.employerCountTotal || dataStore.employers.length;
        document.getElementById("stat-residents").textContent =
            meta.residentCount || dataStore.residentMonthly.reduce((s, d) => {
                s.add(d.participantId); return s;
            }, new Set()).size;
        document.getElementById("stat-months").textContent =
            fullWindow.monthCount || new Set(dataStore.emMonthly.map(d => d.month)).size;

        // 计算城市趋势
        const em = dataStore.emMonthly;
        const months = [...new Set(em.map(d => d.month))].sort();
        const first = fullWindow.start && months.includes(fullWindow.start) ? fullWindow.start : (months[1] || months[0]);
        const last = fullWindow.end && months.includes(fullWindow.end) ? fullWindow.end : months[months.length - 1];

        function avgMonth(m, field) {
            const arr = em.filter(d => d.month === m);
            return arr.reduce((s, d) => s + d[field], 0) / arr.length;
        }
        function fmtPct(v) {
            const sign = v >= 0 ? "▲" : "▼";
            const cls = v >= 0 ? "up" : "down";
            return `<span class="${cls}">${sign} ${(Math.abs(v)*100).toFixed(1)}%</span>`;
        }

        // KPI 卡片
        const prosperityNow = avgMonth(last, "prosperityScore");
        const prosperityStart = avgMonth(first, "prosperityScore");
        document.getElementById("kpi-prosperity").textContent = prosperityNow.toFixed(3);
        document.getElementById("kpi-prosperity-trend").innerHTML =
            `对比 ${first}: ${fmtPct((prosperityNow-prosperityStart)/prosperityStart)}`;

        const healthNow = avgMonth(last, "healthScore");
        const healthStart = avgMonth(first, "healthScore");
        document.getElementById("kpi-health").textContent = healthNow.toFixed(3);
        document.getElementById("kpi-health-trend").innerHTML =
            `对比 ${first}: ${fmtPct((healthNow-healthStart)/healthStart)}`;

        // KPI 卡片：平均流动率（13 月全分析窗口 2022-04 ~ 2023-04）
        // 不取最后一月是因为 2022-05 之后 12 个月流动率均为 0，
        // 仅看最后一月会得到 0.0% 这种有误导性的数值；
        // 改为 13 月整体平均，更能反映 Engagement 市的真实流动水平
        const monthsInWindow = months.filter(m => m >= first && m <= last);
        const turnoverAll = monthsInWindow.reduce((s, m) => s + avgMonth(m, "turnoverRate"), 0) / monthsInWindow.length;
        const turnoverStart = avgMonth(first, "turnoverRate");
        document.getElementById("kpi-turnover").textContent = (turnoverAll*100).toFixed(2) + "%";
        document.getElementById("kpi-turnover-trend").innerHTML =
            `对比 ${first} (${(turnoverStart*100).toFixed(1)}%): ${fmtPct((turnoverAll-turnoverStart)/(turnoverStart||1))}`;

        const dFirst = d.find(x => x.month === first) || d[1] || d[0];
        const dLast = d.find(x => x.month === last) || d[d.length-1];
        document.getElementById("kpi-wage").textContent = "¥" + dLast.avgWage.toFixed(0);
        document.getElementById("kpi-wage-trend").innerHTML =
            `对比 ${first}: ${fmtPct((dLast.avgWage-dFirst.avgWage)/dFirst.avgWage)}`;

        document.getElementById("kpi-savings").textContent = "¥" + dLast.avgNetBalance.toFixed(0);
        document.getElementById("kpi-savings-trend").innerHTML =
            `对比 ${first}: ${fmtPct((dLast.avgNetBalance-dFirst.avgNetBalance)/Math.abs(dFirst.avgNetBalance||1))}`;

        document.getElementById("kpi-transitions").textContent = ts.totalTransitions;
        document.getElementById("kpi-transitions-trend").innerHTML =
            `${(ts.participantsWithTransitionsRate * 100).toFixed(1)}% 居民参与 · 人均累计 ${ts.avgTransitionsPerParticipant.toFixed(2)} 次`;
    }

    function renderTrend() {
        const c = Utils.initChart("chart-overview-trend");
        if (!c) return;
        charts.push(c);

        const em = dataStore.emMonthly;
        const months = [...new Set(em.map(d => d.month))].sort();

        const avgProsperity = months.map(m => {
            const arr = em.filter(d => d.month === m);
            return +(arr.reduce((s, d) => s + d.prosperityScore, 0) / arr.length).toFixed(3);
        });
        const avgHealth = months.map(m => {
            const arr = em.filter(d => d.month === m);
            return +(arr.reduce((s, d) => s + d.healthScore, 0) / arr.length).toFixed(3);
        });
        const avgTurnover = months.map(m => {
            const arr = em.filter(d => d.month === m);
            return +(arr.reduce((s, d) => s + d.turnoverRate * 100, 0) / arr.length).toFixed(2);
        });
        // 活跃企业数 = 当月出现在 emMonthly 中的企业数量（唯一活跃）
        const activeEmployers = months.map(m => em.filter(d => d.month === m).length);

        // 数据静态起点：繁荣度/流动率 从 2022-05 起完全恒定
        // 注：健康度有 ±5‰ 轻微波动（活跃企业数 251→248 变化引发）
        const staticStartMonth = "2022-05";
        const staticStartIdx = months.indexOf(staticStartMonth);

        c.setOption({
            grid: { top: 40, bottom: 50, left: 60, right: 60 },
            tooltip: {
                trigger: "axis",
                formatter: (params) => {
                    const m = params[0].axisValue;
                    let html = `<b>${m}</b><br/>`;
                    params.forEach(p => {
                        const v = typeof p.value === "number" ? p.value.toFixed(p.seriesName.includes("流动率") ? 2 : 3) : p.value;
                        html += `${p.marker} ${p.seriesName}: <b>${v}</b><br/>`;
                    });
                    return html;
                }
            },
            legend: { top: 5, textStyle: { color: "#a0a8be" } },
            xAxis: { type: "category", data: months, axisLabel: { rotate: 30, color: "#a0a8be" } },
            yAxis: [
                { type: "value", name: "繁荣度/健康度", min: 0.2, max: 0.7 },
                { type: "value", name: "流动率(%)", position: "right" }
            ],
            series: [
                { name: "繁荣度", type: "line", smooth: true,
                  data: avgProsperity, itemStyle: { color: "#4f8cff" },
                  lineStyle: { width: 3 }, symbolSize: 6,
                  areaStyle: { color: "rgba(79, 140, 255, 0.1)" },
                  markLine: staticStartIdx > 0 ? {
                    silent: true, symbol: ["none", "none"],
                    lineStyle: { color: "#fbbf24", type: "dashed", width: 1.5 },
                    label: { show: true, formatter: "数据静态起点 (繁荣度/流动率)", color: "#fbbf24", position: "end", fontSize: 10 },
                    data: [{ xAxis: staticStartIdx }]
                  } : undefined },
                { name: "健康度", type: "line", smooth: true,
                  data: avgHealth, itemStyle: { color: "#4ade80" },
                  lineStyle: { width: 3 }, symbolSize: 6,
                  areaStyle: { color: "rgba(74, 222, 128, 0.1)" } },
                { name: "流动率(%)", type: "line", yAxisIndex: 1, smooth: true,
                  data: avgTurnover, itemStyle: { color: "#f87171" },
                  lineStyle: { width: 2, type: "dashed" } },
            ]
        });

        // 在图表下方放置说明文字（避免与标题重叠）
        const dom = document.getElementById("chart-overview-trend");
        let note = document.getElementById("chart-overview-trend-note");
        if (!note) {
            note = document.createElement("div");
            note.id = "chart-overview-trend-note";
            note.style.cssText = "padding:8px 12px;margin-top:4px;font-size:11px;color:#a0a8be;background:rgba(251,191,36,0.06);border-left:2px solid #fbbf24;line-height:1.6;";
            dom.parentNode.insertBefore(note, dom.nextSibling);
        }
        note.innerHTML = `
            <b style="color:#fbbf24">📌 数据特征说明：</b>
            从 <b>2022-05</b> 起，<b>繁荣度</b>完全恒定（恒为 0.448）、<b>流动率</b>完全为 0%；
            但 <b>健康度</b>在 0.479~0.484 之间有 <b>±5‰ 的轻微波动</b>（因活跃企业数从 251 家微调至 248 家所致）。
            可见差异仅来自 2022-03→2022-04 的招聘潮与流动潮；<b>2022-05 之后就业市场进入稳态运行</b>。
        `;
    }

    function renderBizType() {
        const c = Utils.initChart("chart-overview-biztype");
        if (!c) return;
        charts.push(c);

        const o = dataStore.cityOverview;
        const data = Object.entries(o.businessTypeCount).map(([k, v]) => ({
            name: k, value: v,
            itemStyle: { color: Utils.BIZTYPE_COLORS[k] || "#4f8cff" }
        }));

        c.setOption({
            tooltip: {
                trigger: "item",
                formatter: (p) => `<b>${p.name}</b><br/>企业数: ${p.value}<br/>占比: ${(p.percent).toFixed(1)}%`
            },
            legend: { bottom: 0, textStyle: { color: "#a0a8be", fontSize: 11 } },
            series: [{
                type: "pie",
                radius: ["40%", "70%"],
                center: ["50%", "45%"],
                avoidLabelOverlap: true,
                itemStyle: { borderRadius: 6, borderColor: "#1a2540", borderWidth: 2 },
                label: { color: "#e8ecf5", formatter: "{b}\n{c}家" },
                data: data
            }]
        });
    }

    function renderInsights() {
        const o = dataStore.cityOverview;
        const ts = dataStore.transitionSummary;
        const gs = dataStore.groupSummary;
        const meta = dataStore.emMeta || {};
        const fullWindow = meta.fullAnalysisWindow || {};
        const fullWindowText = fullWindow.monthCount
            ? `${fullWindow.monthCount} 个完整月`
            : "主分析窗口";

        const insights = [
            {
                type: "info", icon: "🏙️",
                title: "城市繁荣度",
                bigNum: o.avgProsperity.toFixed(3),
                text: `${o.businessTypeCount["大型稳定企业"] || 0} 家大型稳定企业 + ${o.businessTypeCount["高薪高学历型企业"] || 0} 家高薪高学历企业构成城市经济主力。`
            },
            {
                type: "warning", icon: "⚠️",
                title: "高风险企业",
                bigNum: (o.businessTypeCount["高风险企业"] || 0) + " 家",
                text: "低薪+净流出+高流动率，需重点关注潜在倒闭风险。",
            },
            {
                type: "success", icon: "💰",
                title: "城市财务",
                bigNum: "¥" + dataStore.cityFinancial[dataStore.cityFinancial.length-1].avgNetBalance.toFixed(0),
                text: "居民月均净结余，储蓄率约 67%，整体财务健康。",
            },
            {
                type: "info", icon: "🔄",
                title: "就业流动",
                bigNum: ts.totalTransitions + " 次",
                text: `${fullWindowText}内共有 ${ts.uniqueJobChangers} 人发生跳槽，流动几乎全部集中在 2022-03 ~ 2022-04。`
            },
            {
                type: "warning", icon: "👶",
                title: "低学历有孩",
                bigNum: "¥" + (gs.find(g => g.group === "低学历有孩") ? gs.find(g => g.group === "低学历有孩").avgNetBalance.toFixed(0) : "—"),
                text: "净结余最低，住房压力最大，是社会援助应优先覆盖的群体。",
            },
            {
                type: "success", icon: "🎓",
                title: "高学历无孩",
                bigNum: "¥" + (gs.find(g => g.group === "高学历无孩") ? gs.find(g => g.group === "高学历无孩").avgWage.toFixed(0) : "—"),
                text: "月均工资最高，储蓄能力最强，是城市消费主力。",
            },
        ];

        const html = insights.map(i => `
            <div class="insight-card ${i.type}">
                <h4>${i.icon} ${i.title}</h4>
                <span class="big-num">${i.bigNum}</span>
                <p>${i.text}</p>
            </div>
        `).join("");
        document.getElementById("overview-insights").innerHTML = html;
    }

    return { render };
})();
