/* ============================================
   数据加载模块
   异步加载所有清洗后的 JSON 数据
   ============================================ */

const DataLoader = (() => {
    const cache = {};
    const loading = {};

    async function load(name) {
        if (cache[name]) return cache[name];
        if (loading[name]) return loading[name];
        loading[name] = fetch("data/" + name)
            .then(r => {
                if (!r.ok) throw new Error("Failed to load " + name);
                return r.json();
            })
            .then(data => {
                cache[name] = data;
                delete loading[name];
                return data;
            })
            .catch(err => {
                console.error(err);
                delete loading[name];
                throw err;
            });
        return loading[name];
    }

    return { load };
})();

const DataStore = {
    async loadAll() {
        const [
            employers, emMonthly, emMeta, radar,
            cityFinancial, residentMonthly, residentGroups,
            cityBalance, financialStatusDist, residentBalance,
            jobTransitions, flowEdges,
            mapBounds, commercialBuildings,
            topProsperity, bottomProsperity, groupSummary,
            transitionSummary, cityOverview
        ] = await Promise.all([
            DataLoader.load("employers.json"),
            DataLoader.load("employer_monthly.json"),
            DataLoader.load("employer_monthly_meta.json"),
            DataLoader.load("employer_radar.json"),
            DataLoader.load("city_financial.json"),
            DataLoader.load("resident_monthly.json"),
            DataLoader.load("resident_groups.json"),
            DataLoader.load("city_balance.json"),
            DataLoader.load("financial_status_dist.json"),
            DataLoader.load("resident_balance.json"),
            DataLoader.load("job_transitions.json"),
            DataLoader.load("flow_edges.json"),
            DataLoader.load("map_bounds.json"),
            DataLoader.load("commercial_buildings.json"),
            DataLoader.load("top_prosperity.json"),
            DataLoader.load("bottom_prosperity.json"),
            DataLoader.load("group_summary.json"),
            DataLoader.load("transition_summary.json"),
            DataLoader.load("city_overview.json"),
        ]);

        return {
            employers, emMonthly, emMeta, radar,
            cityFinancial, residentMonthly, residentGroups,
            cityBalance, financialStatusDist, residentBalance,
            jobTransitions, flowEdges,
            mapBounds, commercialBuildings,
            topProsperity, bottomProsperity, groupSummary,
            transitionSummary, cityOverview
        };
    }
};
