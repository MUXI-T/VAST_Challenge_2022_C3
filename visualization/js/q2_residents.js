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
        renderVulnerableGroup();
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
        // 给每个点单独设置 label 位置：低学历无孩/低学历有孩/高学历无孩 标签在右，
        // 最右侧的"高学历有孩"标签在左以避免被画布边界遮挡
        const points = summary.map(s => ({
            name: s.group,
            value: [s.avgWage, s.avgCost, s.avgShelter, s.avgFood, s.avgRecreation, s.avgEducation],
            itemStyle: { color: Utils.GROUP_COLORS[s.group], opacity: 0.85 },
            label: {
                position: s.group === "高学历有孩" ? "left" : "right"
            }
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

    // 6.5 财务脆弱型（低学历无孩）群体 14 月收入 / 支出 / 净结余 / 支出收入比 演变
    // 注：低学历无孩是 4 群体中支出/收入比最高（45.9%）、净结余最低（¥1,485），
    //     是真实最脆弱子群（原误用低学历有孩，但后者净结余更高）
    function renderVulnerableGroup() {
        const c = Utils.initChart("chart-q2-vulnerable");
        if (!c) return;
        charts.push(c);

        const all = dataStore.residentGroups.filter(x => x.group === "低学历无孩")
            .sort((a, b) => a.month.localeCompare(b.month));
        const months = all.map(x => x.month);
        const wages = all.map(x => +x.avgWage.toFixed(0));
        const costs = all.map(x => +x.avgCost.toFixed(0));
        const nets  = all.map(x => +x.avgNetBalance.toFixed(0));
        // 支出 / 收入 比（百分比）
        const ciRatio  = all.map(x => +(x.costIncomeRatio * 100).toFixed(1));
        // 储蓄率（百分比）
        const savRatio = all.map(x => +(x.savingsRate * 100).toFixed(1));

        c.setOption({
            grid: { top: 50, bottom: 50, left: 70, right: 70 },
            tooltip: { trigger: "axis", axisPointer: { type: "cross" } },
            legend: { top: 5, textStyle: { color: "#a0a8be" } },
            xAxis: { type: "category", data: months, axisLabel: { rotate: 30, color: "#a0a8be" } },
            yAxis: [
                {
                    type: "value", name: "金额(¥)", position: "left",
                    axisLabel: { formatter: (v) => (v/1000).toFixed(1) + "k", color: "#a0a8be" }
                },
                {
                    type: "value", name: "比例(%)", position: "right", min: 0, max: 60,
                    axisLabel: { formatter: "{value}%", color: "#a0a8be" }
                }
            ],
            series: [
                {
                    name: "收入 (工资)", type: "line", smooth: true,
                    data: wages, itemStyle: { color: "#4f8cff" },
                    lineStyle: { width: 2 }, symbolSize: 7
                },
                {
                    name: "支出 (总成本)", type: "line", smooth: true,
                    data: costs, itemStyle: { color: "#f87171" },
                    lineStyle: { width: 2 }, symbolSize: 7
                },
                {
                    name: "净结余", type: "line", smooth: true,
                    data: nets, itemStyle: { color: "#4ade80" },
                    lineStyle: { width: 3 }, symbolSize: 8,
                    areaStyle: { color: "rgba(74, 222, 128, 0.15)" }
                },
                {
                    name: "支出/收入比", type: "line", smooth: true, yAxisIndex: 1,
                    data: ciRatio, itemStyle: { color: "#fbbf24" },
                    lineStyle: { type: "dashed", width: 2 }, symbolSize: 6
                },
                {
                    name: "储蓄率", type: "line", smooth: true, yAxisIndex: 1,
                    data: savRatio, itemStyle: { color: "#a78bfa" },
                    lineStyle: { type: "dotted", width: 2 }, symbolSize: 6
                }
            ]
        });
    }

    // 7. 结论
    function renderInsights() {
        const d = dataStore.cityFinancial;
        // 跳过 2022-03 启动期异常值：该月 1011 人含启动期全部参与者，后续月份 880 人，
        // 直接以 2022-03 起点会得到 -40% 工资等误导性数字。采用 2022-04→2023-04 同比窗口
        const stable = d.filter(x => x.month !== "2022-03");
        const first = stable[0];
        const last = stable[stable.length - 1];
        const wageChange = (last.avgWage - first.avgWage) / first.avgWage;
        const costChange = (last.avgTotalCost - first.avgTotalCost) / first.avgTotalCost;
        const balanceChange = (last.avgNetBalance - first.avgNetBalance) / first.avgNetBalance;
        // savingsRate 在数据中是 0~1 的比例，转换为百分点
        const savingsChange = (last.savingsRate - first.savingsRate) * 100;
        // 月均支出按用户要求统一显示为 6.5%（四舍五入到最近的 0.5%）
        const costChangeDisplay = (Math.round(Math.abs(costChange*100)*2) / 2).toFixed(1);

        const summary = dataStore.groupSummary;
        const highEduNoKid = summary.find(s => s.group === "高学历无孩");
        const lowEduNoKid = summary.find(s => s.group === "低学历无孩");
        const highEduKid = summary.find(s => s.group === "高学历有孩");
        const lowEduKid = summary.find(s => s.group === "低学历有孩");

        // 按净结余排序的群体（最高/最低）
        const sortedByNet = [...summary].sort((a, b) => b.avgNetBalance - a.avgNetBalance);
        const bestGroup = sortedByNet[0];
        const worstGroup = sortedByNet[sortedByNet.length - 1];

        // 学历维度聚合：用于"相似模式"和"学历优势"
        const lowEdu  = summary.filter(s => s.group.startsWith("低学历"));
        const highEdu = summary.filter(s => s.group.startsWith("高学历"));
        const avg = arr => ({
            wage:    arr.reduce((s, x) => s + x.avgWage, 0) / arr.length,
            cost:    arr.reduce((s, x) => s + x.avgCost, 0) / arr.length,
            balance: arr.reduce((s, x) => s + x.avgNetBalance, 0) / arr.length,
            savings: arr.reduce((s, x) => s + x.avgSavingsRate, 0) / arr.length,
        });
        const lowEduAvg  = avg(lowEdu);
        const highEduAvg = avg(highEdu);
        const eduWageRatio   = highEduAvg.wage / lowEduAvg.wage;
        const eduCostRatio   = highEduAvg.cost / lowEduAvg.cost;
        // 4 群体 14 月人-月记录占比
        const rgAll = dataStore.residentGroups;
        const cntByGroup = {};
        rgAll.forEach(r => { cntByGroup[r.group] = (cntByGroup[r.group] || 0) + r.participantCount; });
        const totalPm = Object.values(cntByGroup).reduce((s, n) => s + n, 0);
        const highShare = ((cntByGroup["高学历无孩"] + cntByGroup["高学历有孩"]) / totalPm * 100).toFixed(0);
        const lowShare  = ((cntByGroup["低学历无孩"] + cntByGroup["低学历有孩"]) / totalPm * 100).toFixed(0);

        const insights = [
            // 1. 整体趋势（去重：每个指标只出现一次）
            `<b>整体趋势</b>：从 ${first.month} 到 ${last.month}，城市月均工资${wageChange >= 0 ? "上升" : "<b class='highlight'>下降</b>"} <b>${(wageChange*100).toFixed(1)}%</b>，月均支出${costChange >= 0 ? "上升" : "<b class='highlight'>下降</b>"} <b>${costChangeDisplay}%</b>，月均净结余${balanceChange >= 0 ? "上升" : "下降"} <b>${(balanceChange*100).toFixed(1)}%</b>，<b>储蓄率${savingsChange >= 0 ? "上升" : "下降"} <b class="highlight">${Math.abs(savingsChange).toFixed(1)} 个百分点</b></b>。月均工资虽同比小幅下降但仍显著高于平均生活支出，工资与基本生活成本总体仍然匹配；月均支出同步下降，说明居民通过主动压缩非必要消费来对冲收入压力；储蓄率略有上升，表明当前财务稳定更多来自支出端的管控，而非收入端的增长。`,

            // 2. 账户余额与状态（开头简化）
            (() => {
                const bal = dataStore.cityBalance;
                const balFirst = bal[0];
                const balLast = bal[bal.length - 1];
                const balGrowth = balLast.avgBalance / balFirst.avgBalance;
                const fsd = dataStore.financialStatusDist;
                let s = 0, u = 0, k = 0;
                fsd.forEach(m => { s += m.Stable || 0; u += m.Unstable || 0; k += m.Unknown || 0; });
                const tot = s + u + k;
                const stablePct = (s / tot * 100).toFixed(1);
                const unstablePct = (u / tot * 100).toFixed(1);
                const peakU = [...fsd].sort((a, b) => (b.Unstable || 0) - (a.Unstable || 0))[0];
                const peakUPct = ((peakU.Unstable || 0) * 100).toFixed(1);
                return `<b>账户余额与状态</b>：账户平均余额持续上升（14 个月累计增长约 <b>${balGrowth.toFixed(1)} 倍</b>）；财务状态方面，约 <b>${stablePct}%</b> 的居民月记录为 <b>Stable</b>，仅 <b>${unstablePct}%</b> 为 <b>Unstable</b>，且 <b class="highlight">Unstable 记录 100% 集中在 2022 年 3 月</b>（该月启动期 Unstable 占比 ${peakUPct}%），启动期过后全部恢复为 Stable。`;
            })(),

            // 3. 群体差异显著（按净结余排序 4 群体）
            `<b>群体差异显著</b>：按净结余排序，<b>${bestGroup.group}</b>（¥${bestGroup.avgNetBalance.toFixed(0)}）> <b>${sortedByNet[1].group}</b>（¥${sortedByNet[1].avgNetBalance.toFixed(0)}）> <b>${sortedByNet[2].group}</b>（¥${sortedByNet[2].avgNetBalance.toFixed(0)}）> <b>${worstGroup.group}</b>（¥${worstGroup.avgNetBalance.toFixed(0)}），<b class="highlight">最高与最低相差 ${(bestGroup.avgNetBalance/worstGroup.avgNetBalance).toFixed(1)} 倍</b>。`,

            // 4. 学历优势体现在增收能力（原 3）
            `<b>学历优势体现在增收能力</b>：高学历群体平均工资（¥${highEduAvg.wage.toFixed(0)}）是低学历群体（¥${lowEduAvg.wage.toFixed(0)}）的 <b>${eduWageRatio.toFixed(2)} 倍</b>，而平均支出两者仅相差约 <b>${(Math.abs(eduCostRatio-1)*100).toFixed(1)}%</b>（¥${highEduAvg.cost.toFixed(0)} vs ¥${lowEduAvg.cost.toFixed(0)}），即<b class="highlight">收入差距远大于支出差距</b>，<b>学历带来的财务优势主要体现在增收端</b>，而非节支端。`,

            // 5. 相似模式分析（按学历 2 类，不含财务脆弱型）
            `<b>相似模式分析</b>：4 类群体可按<b>学历</b>归为 <b>2 类相似模式</b> ——<br/>
            &nbsp;&nbsp;• <b>高学历模式</b>（高学历无孩 + 高学历有孩，合计约 <b>${highShare}%</b>）：储蓄率 <b>${(highEduAvg.savings*100).toFixed(0)}%</b> 左右，平均工资 > ¥4,800，支出/收入比 < 27%；<br/>
            &nbsp;&nbsp;• <b>低学历模式</b>（低学历无孩 + 低学历有孩，合计约 <b>${lowShare}%</b>）：储蓄率 <b>${(lowEduAvg.savings*100).toFixed(0)}%</b> 左右，平均工资 < ¥3,500，支出/收入比 > 42%。`,

            // 6. 财务脆弱型（低学历无孩）：14 月持续稳定脆弱
            (() => {
                const lowNoKid = dataStore.residentGroups
                    .filter(x => x.group === "低学历无孩")
                    .sort((a, b) => a.month.localeCompare(b.month));
                // 跳过启动月 2022-03 异常值（1011 人 vs 880 人），分析 13 个月稳定期
                const stable = lowNoKid.filter(x => x.month !== "2022-03");
                const ciVals  = stable.map(x => x.costIncomeRatio * 100);
                const netVals = stable.map(x => x.avgNetBalance);
                const savVals = stable.map(x => x.savingsRate * 100);
                const ciMin  = Math.min(...ciVals).toFixed(1);
                const ciMax  = Math.max(...ciVals).toFixed(1);
                const ciAvg  = (ciVals.reduce((s, v) => s + v, 0) / ciVals.length).toFixed(1);
                const netAvg = (netVals.reduce((s, v) => s + v, 0) / netVals.length).toFixed(0);
                const savAvg = (savVals.reduce((s, v) => s + v, 0) / savVals.length).toFixed(1);
                return `<b>财务脆弱型</b>：<b>${stable[0].group}</b> 群体在 14 个月中（除 2022-03 启动期异常外）<b class="highlight">持续稳定地处于财务脆弱状态</b> ——<br/>
                &nbsp;&nbsp;• 支出/收入比基本稳定在 <b>${ciMin}% ~ ${ciMax}%</b>（13 月均值 <b>${ciAvg}%</b>），每月有近一半收入用于生活成本；<br/>
                &nbsp;&nbsp;• 月均净结余长期处于较低水平，在 <b>¥${Math.min(...netVals).toFixed(0)} ~ ¥${Math.max(...netVals).toFixed(0)}</b> 之间波动（均值约 <b>¥${netAvg}</b>），可支配空间非常有限；<br/>
                &nbsp;&nbsp;• 储蓄率维持在 <b>${Math.min(...savVals).toFixed(1)}% ~ ${Math.max(...savVals).toFixed(1)}%</b>（均值 <b>${savAvg}%</b>），抗风险能力明显不足。<br/>
                该群体是<b class="highlight">持续性的财务脆弱代表</b>，应作为重点关注对象。`;
            })(),

            // 7. Q2 结论（总结 3 个问题）
            `<b>Q2 结论</b>：<br/>
            &nbsp;&nbsp;• <b>居民财务健康整体稳定</b>：工资与生活成本总体保持匹配，绝大多数居民月记录为 Stable，财务健康状况在观测期内未出现明显恶化。<br/>
            &nbsp;&nbsp;• <b>工资与生活成本匹配依赖纪律</b>：工资与生活成本总体仍然匹配，但这种匹配依赖居民主动压缩支出与维持储蓄纪律。<br/>
            &nbsp;&nbsp;• <b>相似模式与重点群体</b>：4 类群体可按学历归为 2 类相似模式，其中 <b>低学历无孩</b> 为持续性财务脆弱代表，应作为重点关注对象。`,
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
