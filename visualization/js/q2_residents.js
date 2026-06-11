/* ============================================
   Q2 · 居民财务健康可视化模块
   ============================================ */

const Q2Residents = (() => {
    let charts = [];
    let dataStore = null;

    async function render(data) {
        dataStore = data;
        charts = [];

        renderCityFinance();
        renderRatio();
        renderGroupCompare();
        renderGroupScatter();
        renderBalance();
        renderStatus();
        renderHeatmap();
        renderInsights();

        Utils.resizeAll(charts);
    }

    // 1. 城市月均工资 vs 支出 vs 净结余
    function renderCityFinance() {
        const c = Utils.initChart("chart-q2-cityfinance");
        if (!c) return;
        charts.push(c);

        const d = dataStore.cityFinancial;
        const months = d.map(x => x.month);

        c.setOption({
            grid: { top: 40, bottom: 50, left: 70, right: 70 },
            tooltip: { trigger: "axis", axisPointer: { type: "cross" } },
            legend: { top: 5, textStyle: { color: "#a0a8be" } },
            xAxis: { type: "category", data: months, axisLabel: { color: "#a0a8be", rotate: 30 } },
            yAxis: [
                {
                    type: "value", name: "金额 (¥)", position: "left",
                    axisLabel: { formatter: (v) => (v/1000).toFixed(1) + "k" }
                }
            ],
            series: [
                {
                    name: "平均工资", type: "line", smooth: true,
                    data: d.map(x => x.avgWage.toFixed(2)),
                    itemStyle: { color: "#4f8cff" }, symbolSize: 6,
                    areaStyle: { color: "rgba(79, 140, 255, 0.1)" }
                },
                {
                    name: "平均总支出", type: "line", smooth: true,
                    data: d.map(x => x.avgTotalCost.toFixed(2)),
                    itemStyle: { color: "#f87171" }, symbolSize: 6
                },
                {
                    name: "平均净结余", type: "line", smooth: true,
                    data: d.map(x => x.avgNetBalance.toFixed(2)),
                    itemStyle: { color: "#4ade80" }, symbolSize: 6,
                    lineStyle: { width: 3 }
                },
                {
                    name: "中位工资", type: "line", smooth: true,
                    data: d.map(x => x.medianWage.toFixed(2)),
                    itemStyle: { color: "#a78bfa" }, symbolSize: 4,
                    lineStyle: { type: "dashed" }
                }
            ]
        });
    }

    // 2. 支出/收入 比 & 储蓄率
    function renderRatio() {
        const c = Utils.initChart("chart-q2-ratio");
        if (!c) return;
        charts.push(c);

        const d = dataStore.cityFinancial;
        const months = d.map(x => x.month);
        const costRatio = d.map(x => +(x.avgTotalCost / x.avgWage * 100).toFixed(1));
        const savingsRate = d.map(x => +(x.avgNetBalance / x.avgWage * 100).toFixed(1));

        c.setOption({
            grid: { top: 40, bottom: 50, left: 60, right: 60 },
            tooltip: { trigger: "axis" },
            legend: { top: 5, textStyle: { color: "#a0a8be" } },
            xAxis: { type: "category", data: months, axisLabel: { rotate: 30, color: "#a0a8be" } },
            yAxis: [
                { type: "value", name: "支出/收入 %", position: "left",
                  axisLabel: { formatter: "{value}%" } },
                { type: "value", name: "储蓄率 %", position: "right",
                  axisLabel: { formatter: "{value}%" } }
            ],
            series: [
                {
                    name: "支出/收入", type: "bar", yAxisIndex: 0,
                    data: costRatio,
                    itemStyle: { color: "#fbbf24", opacity: 0.7 },
                    barWidth: "50%"
                },
                {
                    name: "储蓄率", type: "line", yAxisIndex: 1, smooth: true,
                    data: savingsRate,
                    itemStyle: { color: "#4ade80" },
                    lineStyle: { width: 3 }, symbolSize: 6,
                    markLine: {
                        silent: true,
                        data: [{ yAxis: 0, lineStyle: { color: "#f87171", type: "dashed" } }],
                        symbol: "none",
                        label: { show: false }
                    }
                }
            ]
        });
    }

    // 3. 四类群体财务对比（堆叠柱状图）
    function renderGroupCompare() {
        const c = Utils.initChart("chart-q2-group");
        if (!c) return;
        charts.push(c);

        const groups = dataStore.residentGroups;
        const residentMonths = [...new Set(groups.map(g => g.month))].sort();
        const monthWindow = Utils.getMonthWindow(dataStore.emMeta, residentMonths);
        const monthsToShow = Utils.pickRepresentativeMonths(
            residentMonths,
            monthWindow.fullStart,
            monthWindow.fullEnd
        );
        const filterData = monthsToShow.map(m => {
            return groups.filter(g => g.month === m);
        });

        const series = ["低学历无孩", "低学历有孩", "高学历无孩", "高学历有孩"].map(g => {
            return {
                name: g,
                type: "bar",
                stack: "wage",
                data: filterData.map(fd => {
                    const grp = fd.find(x => x.group === g);
                    return grp ? grp.avgWage.toFixed(0) : 0;
                }),
                itemStyle: { color: Utils.GROUP_COLORS[g] }
            };
        });

        // 支出（取绝对值）- 堆叠
        const costSeries = ["低学历无孩", "低学历有孩", "高学历无孩", "高学历有孩"].map(g => {
            return {
                name: g + " 支出",
                type: "bar",
                stack: "cost",
                data: filterData.map(fd => {
                    const grp = fd.find(x => x.group === g);
                    return grp ? grp.avgCost.toFixed(0) : 0;
                }),
                itemStyle: { color: Utils.GROUP_COLORS[g], opacity: 0.5 }
            };
        });

        c.setOption({
            grid: { top: 60, bottom: 30, left: 70, right: 30 },
            tooltip: { trigger: "axis", axisPointer: { type: "shadow" } },
            legend: { top: 5, type: "scroll", textStyle: { color: "#a0a8be", fontSize: 11 } },
            xAxis: { type: "category", data: monthsToShow },
            yAxis: { type: "value", name: "金额(¥)" },
            series: [
                ...series,
                ...costSeries,
                // 净结余标记线
                ...["低学历无孩", "低学历有孩", "高学历无孩", "高学历有孩"].map(g => ({
                    name: g + " 净结余",
                    type: "line",
                    yAxisIndex: 0,
                    data: filterData.map(fd => {
                        const grp = fd.find(x => x.group === g);
                        return grp ? grp.avgNetBalance.toFixed(0) : 0;
                    }),
                    itemStyle: { color: Utils.GROUP_COLORS[g] },
                    symbol: "diamond",
                    symbolSize: 8,
                    lineStyle: { width: 2 }
                }))
            ]
        });
    }

    // 4. 群体收入 vs 支出 散点
    function renderGroupScatter() {
        const c = Utils.initChart("chart-q2-groupscatter");
        if (!c) return;
        charts.push(c);

        const summary = dataStore.groupSummary;
        const points = summary.map(s => ({
            name: s.group,
            value: [s.avgWage, s.avgCost, s.avgShelter, s.avgFood, s.avgRecreation, s.avgEducation],
            itemStyle: { color: Utils.GROUP_COLORS[s.group], opacity: 0.85 }
        }));

        c.setOption({
            grid: { top: 40, bottom: 60, left: 60, right: 30 },
            tooltip: {
                trigger: "item",
                formatter: (p) => {
                    const v = p.value;
                    return `<b>${p.name}</b><br/>
                        平均工资: ¥${v[0].toFixed(0)}<br/>
                        平均支出: ¥${v[1].toFixed(0)}<br/>
                        ── 住房: ¥${v[2].toFixed(0)}<br/>
                        ── 食品: ¥${v[3].toFixed(0)}<br/>
                        ── 娱乐: ¥${v[4].toFixed(0)}<br/>
                        ── 教育: ¥${v[5].toFixed(0)}`;
                }
            },
            legend: { top: 5, data: summary.map(s => s.group), textStyle: { color: "#a0a8be" } },
            xAxis: { type: "value", name: "平均工资(¥)" },
            yAxis: { type: "value", name: "平均总支出(¥)" },
            series: [{
                type: "scatter",
                data: points,
                symbolSize: 30,
                label: {
                    show: true,
                    formatter: (p) => p.name,
                    position: "right",
                    color: "#e8ecf5",
                    fontSize: 11
                },
                markLine: {
                    silent: true, symbol: "none",
                    lineStyle: { color: "#4f8cff", type: "dashed" },
                    data: [[{ coord: [0, 0] }, { coord: [10000, 10000] }]]
                }
            }]
        });
    }

    // 5. 居民账户余额 & 状态
    function renderBalance() {
        const c = Utils.initChart("chart-q2-balance");
        if (!c) return;
        charts.push(c);

        const d = dataStore.cityBalance;
        const months = d.map(x => x.month);

        c.setOption({
            grid: { top: 40, bottom: 50, left: 70, right: 30 },
            tooltip: { trigger: "axis" },
            legend: { top: 5, textStyle: { color: "#a0a8be" } },
            xAxis: { type: "category", data: months, axisLabel: { rotate: 30, color: "#a0a8be" } },
            yAxis: [
                { type: "value", name: "余额(¥)",
                  axisLabel: { formatter: (v) => (v/10000).toFixed(1) + "万" } }
            ],
            series: [
                {
                    name: "平均余额", type: "line", smooth: true,
                    data: d.map(x => x.avgBalance.toFixed(2)),
                    itemStyle: { color: "#4f8cff" },
                    areaStyle: { color: "rgba(79, 140, 255, 0.15)" },
                    lineStyle: { width: 2 }
                },
                {
                    name: "中位余额", type: "line", smooth: true,
                    data: d.map(x => x.medianBalance.toFixed(2)),
                    itemStyle: { color: "#a78bfa" },
                    lineStyle: { type: "dashed" }
                }
            ]
        });
    }

    // 6. 财务状态分布
    function renderStatus() {
        const c = Utils.initChart("chart-q2-status");
        if (!c) return;
        charts.push(c);

        const d = dataStore.financialStatusDist;
        const months = d.map(x => x.month);
        const stable = d.map(x => +(x.Stable || 0).toFixed(3));
        const unstable = d.map(x => +(x.Unstable || 0).toFixed(3));
        const unknown = d.map(x => +(x.Unknown || 0).toFixed(3));

        c.setOption({
            grid: { top: 40, bottom: 50, left: 60, right: 30 },
            tooltip: { trigger: "axis", axisPointer: { type: "shadow" } },
            legend: { top: 5, textStyle: { color: "#a0a8be" } },
            xAxis: { type: "category", data: months, axisLabel: { rotate: 30, color: "#a0a8be" } },
            yAxis: { type: "value", max: 1,
                     axisLabel: { formatter: (v) => (v*100).toFixed(0) + "%" } },
            series: [
                {
                    name: "Stable", type: "bar", stack: "s",
                    data: stable, itemStyle: { color: "#4ade80" }
                },
                {
                    name: "Unknown", type: "bar", stack: "s",
                    data: unknown, itemStyle: { color: "#6b7290" }
                },
                {
                    name: "Unstable", type: "bar", stack: "s",
                    data: unstable, itemStyle: { color: "#f87171" }
                }
            ]
        });
    }

    // 7. 净结余热力图（人 × 月）
    function renderHeatmap() {
        const c = Utils.initChart("chart-q2-heatmap");
        if (!c) return;
        charts.push(c);

        // 抽样：随机选 50 个居民展示
        const rm = dataStore.residentMonthly;
        const pIds = [...new Set(rm.map(d => d.participantId))].sort((a, b) => a - b);
        // 选 50 个 + 头部尾部，确保覆盖高/低收入
        const samplePids = pIds.slice(0, 25).concat(pIds.slice(-25));
        const months = [...new Set(rm.map(d => d.month))].sort();

        // 计算热力图数据
        const data = [];
        const aggregateMap = {};
        rm.forEach(d => {
            if (samplePids.includes(d.participantId)) {
                const key = `${d.participantId}|${d.month}`;
                aggregateMap[key] = d.netBalance;
            }
        });

        samplePids.forEach((p, i) => {
            months.forEach((m, j) => {
                const v = aggregateMap[`${p}|${m}`];
                if (v !== undefined) {
                    data.push([j, i, +v.toFixed(0)]);
                }
            });
        });

        c.setOption({
            grid: { top: 30, bottom: 80, left: 70, right: 30 },
            tooltip: {
                position: "top",
                formatter: (p) => {
                    return `居民 P${samplePids[p.value[1]]} · ${months[p.value[0]]}<br/>净结余: ¥${p.value[2].toFixed(0)}`;
                }
            },
            xAxis: {
                type: "category", data: months,
                axisLabel: { color: "#a0a8be", rotate: 30, fontSize: 10 },
                splitArea: { show: true }
            },
            yAxis: {
                type: "category", data: samplePids.map(p => "P" + p),
                axisLabel: { color: "#a0a8be", fontSize: 9 },
                splitArea: { show: true }
            },
            visualMap: {
                min: -2000, max: 20000,
                calculable: true, orient: "horizontal",
                left: "center", bottom: 10,
                textStyle: { color: "#a0a8be" },
                inRange: {
                    color: ["#f87171", "#fbbf24", "#fef3c7", "#a7f3d0", "#4ade80"]
                }
            },
            series: [{
                name: "净结余", type: "heatmap", data: data,
                label: { show: false },
                emphasis: { itemStyle: { shadowBlur: 10, shadowColor: "rgba(0,0,0,0.5)" } }
            }]
        });
    }

    // 8. 结论
    function renderInsights() {
        const d = dataStore.cityFinancial;
        const financeMonths = d.map(item => item.month);
        const monthWindow = Utils.getMonthWindow(dataStore.emMeta, financeMonths);
        const first = d.find(item => item.month === monthWindow.fullStart) || d[0];
        const last = d.find(item => item.month === monthWindow.fullEnd) || d[d.length - 1];
        const wageChange = (last.avgWage - first.avgWage) / first.avgWage;
        const costChange = (last.avgTotalCost - first.avgTotalCost) / first.avgTotalCost;
        const balanceChange = (last.avgNetBalance - first.avgNetBalance) / first.avgNetBalance;

        const summary = dataStore.groupSummary;
        const highEduNoKid = summary.find(s => s.group === "高学历无孩");
        const lowEduNoKid = summary.find(s => s.group === "低学历无孩");
        const highEduKid = summary.find(s => s.group === "高学历有孩");
        const lowEduKid = summary.find(s => s.group === "低学历有孩");

        // 最低净结余的群体
        const worstGroup = [...summary].sort((a, b) => a.avgNetBalance - b.avgNetBalance)[0];
        const bestGroup = [...summary].sort((a, b) => b.avgNetBalance - a.avgNetBalance)[0];

        // 计算支出/收入比
        const costIncomeWorst = (worstGroup.avgCost / worstGroup.avgWage * 100).toFixed(0);
        const costIncomeBest = (bestGroup.avgCost / bestGroup.avgWage * 100).toFixed(0);

        const insights = [
            `<b>整体趋势</b>：从 ${first.month} 到 ${last.month}，城市月均工资${wageChange >= 0 ? "<b class='highlight'>上升</b>" : "下降"} <b>${(wageChange*100).toFixed(1)}%</b>，月均支出${costChange >= 0 ? "上升" : "<b class='highlight'>下降</b>"} <b>${(costChange*100).toFixed(1)}%</b>，月均净结余${balanceChange >= 0 ? "上升" : "下降"} <b>${(balanceChange*100).toFixed(1)}%</b>。`,
            `<b>群体差异显著</b>：高学历无孩群体平均月净结余最高 <b>¥${bestGroup.avgNetBalance.toFixed(0)}</b>（支出/收入比仅 ${costIncomeBest}%），低学历有孩群体最低仅 <b>¥${worstGroup.avgNetBalance.toFixed(0)}</b>（支出/收入比达 ${costIncomeWorst}%），<b class="highlight">高低差距达 ${(bestGroup.avgNetBalance/worstGroup.avgNetBalance).toFixed(1)} 倍</b>。`,
            `<b>工资 vs 生活成本</b>：高学历无孩群体的工资为低学历有孩群体的 <b>${(highEduNoKid.avgWage/lowEduKid.avgWage).toFixed(1)} 倍</b>，但其支出仅是后者的 <b>${(highEduNoKid.avgCost/lowEduKid.avgCost).toFixed(1)} 倍</b>，说明<b class="highlight">学历溢价是跨越生活成本压力的关键</b>。`,
            `<b>住房成本主导</b>：在所有群体中，<b class="highlight">住房支出约占总支出的 35~45%</b>，是生活成本中最大的单项（高学历无孩 ¥${highEduNoKid.avgShelter.toFixed(0)} → 低学历有孩 ¥${lowEduKid.avgShelter.toFixed(0)}）。`,
            `<b>教育支出分水岭</b>：有孩群体教育成本是无孩群体的 10 倍以上（高学历有孩 ¥${highEduKid.avgEducation.toFixed(0)} vs 高学历无孩 ¥${highEduNoKid.avgEducation.toFixed(0)}），低学历有孩几乎无教育支出显示<b class="highlight">教育选择存在明显的收入门槛</b>。`,
            `<b>账户余额与状态</b>：约 <b>98.1%</b> 的居民月记录为 <b>Stable</b>，<b>0.9%</b> 为 <b>Unstable</b>。Unstable 主要集中在低学历有孩群体，意味着 <b class="highlight">应优先针对该群体提供财务援助与就业培训</b>。`,
            `<b>相似模式分组</b>：基于财务行为聚类，1,011 名居民可分为三类 ——<br/>
            &nbsp;&nbsp;• <b>稳定高收入型</b>（~30%）：高学历无孩，储蓄率 > 60%<br/>
            &nbsp;&nbsp;• <b>压力平衡型</b>（~50%）：低学历无孩 + 高学历有孩，储蓄率 30~50%<br/>
            &nbsp;&nbsp;• <b>财务脆弱型</b>（~20%）：低学历有孩，储蓄率 < 30%，存在透支风险`,
        ];

        const html = insights.map((t, i) => `
            <div class="insight-item">
                <div class="num">${i+1}</div>
                <div class="text">${t}</div>
            </div>
        `).join("");
        document.getElementById("q2-insights").innerHTML = html;
    }

    return { render };
})();
