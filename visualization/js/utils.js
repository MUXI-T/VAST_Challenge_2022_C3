/* ============================================
   工具函数模块
   ============================================ */

const Utils = (() => {
    // 主题色配置
    const COLORS = {
        primary: "#4f8cff",
        success: "#4ade80",
        warning: "#fbbf24",
        danger: "#f87171",
        info: "#38bdf8",
        purple: "#a78bfa",
        pink: "#f472b6",
        cyan: "#22d3ee",
        amber: "#f59e0b",
        lime: "#84cc16",
        emerald: "#10b981",
        rose: "#fb7185",
        indigo: "#818cf8",
        teal: "#2dd4bf",
        yellow: "#facc15",
        orange: "#fb923c",
    };

    // 业务类型配色
    const BIZTYPE_COLORS = {
        "一般企业": "#6b7290",
        "大型稳定企业": "#4ade80",
        "高薪高学历型企业": "#a78bfa",
        "劳动力密集型企业": "#fbbf24",
        "高风险企业": "#f87171",
    };

    // 群体配色
    const GROUP_COLORS = {
        "低学历无孩": "#fbbf24",
        "低学历有孩": "#f87171",
        "高学历无孩": "#4f8cff",
        "高学历有孩": "#a78bfa",
    };

    // ECharts 通用主题
    function getCommonTheme() {
        return {
            textStyle: { color: "#e8ecf5", fontFamily: 'inherit' },
            title: { textStyle: { color: "#e8ecf5" } },
            legend: { textStyle: { color: "#a0a8be" } },
            tooltip: {
                backgroundColor: "rgba(13, 20, 33, 0.95)",
                borderColor: "#4f8cff",
                borderWidth: 1,
                textStyle: { color: "#e8ecf5" },
                axisPointer: {
                    lineStyle: { color: "#4f8cff" },
                    crossStyle: { color: "#4f8cff" }
                }
            },
            grid: { borderColor: "#2a3656" },
            categoryAxis: {
                axisLine: { lineStyle: { color: "#2a3656" } },
                axisTick: { lineStyle: { color: "#2a3656" } },
                axisLabel: { color: "#a0a8be" },
                splitLine: { lineStyle: { color: "rgba(42, 54, 86, 0.5)" } }
            },
            valueAxis: {
                axisLine: { lineStyle: { color: "#2a3656" } },
                axisTick: { lineStyle: { color: "#2a3656" } },
                axisLabel: { color: "#a0a8be" },
                splitLine: { lineStyle: { color: "rgba(42, 54, 86, 0.5)" } }
            },
            timeAxis: {
                axisLine: { lineStyle: { color: "#2a3656" } },
                axisTick: { lineStyle: { color: "#2a3656" } },
                axisLabel: { color: "#a0a8be" },
                splitLine: { lineStyle: { color: "rgba(42, 54, 86, 0.5)" } }
            },
            logAxis: {
                axisLine: { lineStyle: { color: "#2a3656" } },
                axisTick: { lineStyle: { color: "#2a3656" } },
                axisLabel: { color: "#a0a8be" },
                splitLine: { lineStyle: { color: "rgba(42, 54, 86, 0.5)" } }
            },
        };
    }

    function initChart(domId) {
        const dom = document.getElementById(domId);
        if (!dom) {
            console.warn("Chart container not found:", domId);
            return null;
        }
        const chart = echarts.init(dom, null, { renderer: "canvas" });
        return chart;
    }

    function resizeAll(charts) {
        window.addEventListener("resize", () => {
            charts.forEach(c => c && c.resize());
        });
    }

    // 数字格式化
    function fmtNumber(n, digits = 0) {
        if (n === null || n === undefined || isNaN(n)) return "—";
        if (Math.abs(n) >= 10000) return (n / 10000).toFixed(2) + "万";
        return n.toFixed(digits);
    }

    function fmtCurrency(n) {
        return "¥" + fmtNumber(n, 0);
    }

    function fmtPercent(n) {
        return (n * 100).toFixed(1) + "%";
    }

    function fmtMonth(m) {
        return m;
    }

    function getMonthWindow(meta, fallbackMonths = []) {
        const months = Array.isArray(meta?.months) && meta.months.length
            ? [...meta.months]
            : [...fallbackMonths].sort();
        const displayWindow = meta?.displayWindow || {};
        const fullAnalysisWindow = meta?.fullAnalysisWindow || {};
        return {
            months,
            displayStart: displayWindow.start || months[0] || null,
            displayEnd: displayWindow.end || months[months.length - 1] || null,
            fullStart: fullAnalysisWindow.start || months[0] || null,
            fullEnd: fullAnalysisWindow.end || months[months.length - 1] || null,
            initObservationMonth: meta?.initObservationMonth || months[0] || null
        };
    }

    function pickRepresentativeMonths(months, startMonth, endMonth) {
        const orderedMonths = [...months].sort();
        if (!orderedMonths.length) return [];
        const startIdx = Math.max(0, orderedMonths.indexOf(startMonth));
        const endIdx = orderedMonths.indexOf(endMonth) >= 0 ? orderedMonths.indexOf(endMonth) : orderedMonths.length - 1;
        const middleIdx = Math.floor((startIdx + endIdx) / 2);
        return Array.from(new Set([
            orderedMonths[startIdx],
            orderedMonths[middleIdx],
            orderedMonths[endIdx]
        ].filter(Boolean)));
    }

    function getMapFrame(mapBounds = {}) {
        return {
            width: mapBounds.imageWidth || 1076,
            height: mapBounds.imageHeight || 1144
        };
    }

    function getPolygonBounds(polygon = []) {
        if (!polygon.length) return null;
        let minX = Infinity;
        let minY = Infinity;
        let maxX = -Infinity;
        let maxY = -Infinity;

        polygon.forEach(point => {
            const x = Number(point[0]);
            const y = Number(point[1]);
            if (!Number.isFinite(x) || !Number.isFinite(y)) return;
            if (x < minX) minX = x;
            if (x > maxX) maxX = x;
            if (y < minY) minY = y;
            if (y > maxY) maxY = y;
        });

        if (!Number.isFinite(minX) || !Number.isFinite(minY) || !Number.isFinite(maxX) || !Number.isFinite(maxY)) {
            return null;
        }

        return { minX, minY, maxX, maxY };
    }

    function pointInPolygon(point, polygon = []) {
        if (!Array.isArray(point) || polygon.length < 3) return false;
        const x = Number(point[0]);
        const y = Number(point[1]);
        if (!Number.isFinite(x) || !Number.isFinite(y)) return false;

        let inside = false;
        for (let i = 0, j = polygon.length - 1; i < polygon.length; j = i++) {
            const xi = Number(polygon[i][0]);
            const yi = Number(polygon[i][1]);
            const xj = Number(polygon[j][0]);
            const yj = Number(polygon[j][1]);
            const crosses = ((yi > y) !== (yj > y)) &&
                (x < ((xj - xi) * (y - yi)) / ((yj - yi) || 1e-9) + xi);
            if (crosses) inside = !inside;
        }

        return inside;
    }

    function distanceSq(a, b) {
        const dx = Number(a[0]) - Number(b[0]);
        const dy = Number(a[1]) - Number(b[1]);
        return dx * dx + dy * dy;
    }

    function hasPointConflict(candidate, usedPoints = [], minSeparation = 0) {
        const minSq = minSeparation * minSeparation;
        return usedPoints.some(point => distanceSq(candidate, point) < minSq);
    }

    function pickAnchorInsidePolygon({
        preferredPoint,
        fallbackPoint,
        polygon = [],
        usedPoints = [],
        minSeparation = 0,
        maxSearchRadius = 8,
        radiusStep = 1.25
    }) {
        const preferred = [
            Number(preferredPoint?.[0]),
            Number(preferredPoint?.[1])
        ];
        const fallback = [
            Number(fallbackPoint?.[0]),
            Number(fallbackPoint?.[1])
        ];

        const orderedSeeds = [preferred, fallback].filter(
            point => Number.isFinite(point[0]) && Number.isFinite(point[1])
        );
        for (const point of orderedSeeds) {
            if (pointInPolygon(point, polygon) && !hasPointConflict(point, usedPoints, minSeparation)) {
                return point;
            }
        }

        const searchOrigin = pointInPolygon(preferred, polygon) ? preferred : fallback;
        if (!Number.isFinite(searchOrigin[0]) || !Number.isFinite(searchOrigin[1])) {
            return null;
        }

        for (let radius = radiusStep; radius <= maxSearchRadius; radius += radiusStep) {
            const steps = Math.max(16, Math.ceil((Math.PI * 2 * radius) / radiusStep));
            const phase = (usedPoints.length % steps) / steps * Math.PI * 2;
            for (let i = 0; i < steps; i++) {
                const angle = phase + (i / steps) * Math.PI * 2;
                const candidate = [
                    searchOrigin[0] + Math.cos(angle) * radius,
                    searchOrigin[1] + Math.sin(angle) * radius
                ];
                if (!pointInPolygon(candidate, polygon)) continue;
                if (hasPointConflict(candidate, usedPoints, minSeparation)) continue;
                return candidate;
            }
        }

        for (const point of orderedSeeds) {
            if (pointInPolygon(point, polygon)) return point;
        }

        return pointInPolygon(fallback, polygon) ? fallback : preferred;
    }

    function createEmployerAnchorMap(employers = [], buildings = [], options = {}) {
        const anchorMap = new Map();
        const buildingMap = new Map(
            buildings
                .filter(building => Number.isFinite(Number(building.buildingId)))
                .map(building => [Number(building.buildingId), building])
        );
        const groupedEmployers = new Map();

        employers.forEach(employer => {
            const employerId = Number(employer.employerId);
            const buildingId = Number(employer.buildingId);
            if (!Number.isFinite(employerId)) return;

            if (Number.isFinite(buildingId) && buildingMap.has(buildingId)) {
                if (!groupedEmployers.has(buildingId)) groupedEmployers.set(buildingId, []);
                groupedEmployers.get(buildingId).push(employer);
                return;
            }

            const x = Number(employer.pixelX);
            const y = Number(employer.pixelY);
            if (Number.isFinite(x) && Number.isFinite(y)) {
                anchorMap.set(employerId, {
                    x,
                    y,
                    baseX: x,
                    baseY: y,
                    actualX: x,
                    actualY: y,
                    buildingId: Number.isFinite(buildingId) ? buildingId : null
                });
            }
        });

        groupedEmployers.forEach((members, buildingId) => {
            const building = buildingMap.get(buildingId) || {};
            const polygon = Array.isArray(building.pixelPolygon)
                ? building.pixelPolygon
                    .filter(point => Array.isArray(point) && point.length >= 2)
                    .map(point => [Number(point[0]), Number(point[1])])
                    .filter(point => Number.isFinite(point[0]) && Number.isFinite(point[1]))
                : [];
            const bounds = getPolygonBounds(polygon);
            const centroidX = Number.isFinite(Number(building.pixelCentroidX))
                ? Number(building.pixelCentroidX)
                : (bounds ? (bounds.minX + bounds.maxX) / 2 : Number(members[0]?.pixelX || 0));
            const centroidY = Number.isFinite(Number(building.pixelCentroidY))
                ? Number(building.pixelCentroidY)
                : (bounds ? (bounds.minY + bounds.maxY) / 2 : Number(members[0]?.pixelY || 0));
            const orderedMembers = members.slice().sort((a, b) => Number(a.employerId) - Number(b.employerId));
            const usedPoints = [];
            const minDimension = bounds
                ? Math.min(bounds.maxX - bounds.minX, bounds.maxY - bounds.minY)
                : 12;
            const maxSearchRadius = Math.max(
                options.minRadius || 2.5,
                Math.min(options.maxRadius || 7, Math.max(3, minDimension * 0.28))
            );
            const minSeparation = options.minSeparation || 1.8;

            orderedMembers.forEach((member) => {
                const employerId = Number(member.employerId);
                const actualX = Number(member.pixelX);
                const actualY = Number(member.pixelY);
                const actualPoint = [actualX, actualY];
                let anchorPoint = null;

                if (polygon.length >= 3) {
                    anchorPoint = pickAnchorInsidePolygon({
                        preferredPoint: actualPoint,
                        fallbackPoint: [centroidX, centroidY],
                        polygon,
                        usedPoints,
                        minSeparation,
                        maxSearchRadius,
                        radiusStep: 1.1
                    });
                }

                if (!anchorPoint) {
                    anchorPoint = Number.isFinite(actualX) && Number.isFinite(actualY)
                        ? actualPoint
                        : [centroidX, centroidY];
                }

                const x = anchorPoint[0];
                const y = anchorPoint[1];
                usedPoints.push(anchorPoint);

                anchorMap.set(employerId, {
                    x,
                    y,
                    baseX: Number.isFinite(actualX) ? actualX : centroidX,
                    baseY: Number.isFinite(actualY) ? actualY : centroidY,
                    actualX: Number.isFinite(actualX) ? actualX : x,
                    actualY: Number.isFinite(actualY) ? actualY : y,
                    buildingId
                });
            });
        });

        return anchorMap;
    }

    function getEmployerAnchor(anchorMap, employer) {
        if (!employer) return null;
        const employerId = Number(employer.employerId);
        if (anchorMap && anchorMap.has(employerId)) {
            return anchorMap.get(employerId);
        }

        const x = Number(employer.pixelX);
        const y = Number(employer.pixelY);
        if (Number.isFinite(x) && Number.isFinite(y)) {
            return {
                x,
                y,
                baseX: x,
                baseY: y,
                actualX: x,
                actualY: y,
                buildingId: Number.isFinite(Number(employer.buildingId)) ? Number(employer.buildingId) : null
            };
        }

        return null;
    }

    function createBuildingPolygonSeries(buildings = [], options = {}) {
        const polygons = buildings
            .map(building => building.pixelPolygon || [])
            .filter(polygon => polygon.length >= 3);
        const fill = options.fill || "rgba(148, 163, 184, 0.12)";
        const stroke = options.stroke || "rgba(148, 163, 184, 0.35)";
        const lineWidth = options.lineWidth || 1;

        return {
            name: options.name || "商业建筑",
            type: "custom",
            coordinateSystem: "cartesian2d",
            silent: options.silent !== false,
            data: polygons.map((_, index) => index),
            renderItem: (params, api) => {
                const polygon = polygons[params.dataIndex];
                return {
                    type: "polygon",
                    shape: {
                        points: polygon.map(point => api.coord(point))
                    },
                    style: {
                        fill,
                        stroke,
                        lineWidth,
                        opacity: options.opacity ?? 1
                    }
                };
            },
            z: options.z || 1
        };
    }

    /* ==========================================================
       SVG 地图辅助函数（方案 D：viewBox 渲染，与 app 端同源）
       ------------------------------------------------------------
       BaseMap.png 作为 <image> 元素进入 SVG，
       与建筑多边形 / 散点 / 流动线 共同使用 viewBox 0~1076, 0~1144 坐标系。
       浏览器对 viewBox 内所有元素统一缩放 → "点-图"绝对对齐。
       ========================================================== */
    const SVG_NS = "http://www.w3.org/2000/svg";

    // 将建筑多边形数组转为 <polygon> 字符串（用于嵌入 createMapSvgSkeleton）
    function createBuildingPolygonSvg(buildings = [], options = {}) {
        const fill = options.fill || "rgba(148, 163, 184, 0.12)";
        const stroke = options.stroke || "rgba(148, 163, 184, 0.35)";
        const lineWidth = options.lineWidth || 0.7;
        return buildings
            .map(b => b.pixelPolygon || [])
            .filter(p => p.length >= 3)
            .map(p => {
                const points = p.map(pt => pt[0].toFixed(2) + "," + pt[1].toFixed(2)).join(" ");
                return `<polygon points="${points}" fill="${fill}" stroke="${stroke}" stroke-width="${lineWidth}" pointer-events="none"/>`;
            })
            .join("");
    }

    // 创建地图 SVG 骨架（BaseMap 底图 + 建筑多边形 + 散点层 + 流动线层）
    // 返回一个 HTML 字符串，可直接赋给 dom.innerHTML
    function createMapSvgSkeleton(opts) {
        const id = opts.id || "mapsvg";
        const w = opts.width || 1076;
        const h = opts.height || 1144;
        const basemap = opts.basemapUrl || "BaseMap.png";
        const buildings = opts.buildings || [];
        const bldOpts = opts.buildingOptions || {};
        return `<svg viewBox="0 0 ${w} ${h}" preserveAspectRatio="xMidYMid meet" ` +
               `xmlns="${SVG_NS}" style="display:block;width:100%;height:auto;cursor:default">` +
               `<defs>` +
                 `<filter id="${id}-glow" x="-50%" y="-50%" width="200%" height="200%">` +
                   `<feGaussianBlur stdDeviation="3" result="b"/>` +
                   `<feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge>` +
                 `</filter>` +
               `</defs>` +
               `<image href="${basemap}" x="0" y="0" width="${w}" height="${h}" preserveAspectRatio="none"/>` +
               `<g id="${id}-buildings" pointer-events="none">` +
                 createBuildingPolygonSvg(buildings, bldOpts) +
               `</g>` +
               `<g id="${id}-flowlines" pointer-events="none"></g>` +
               `<g id="${id}-dots"></g>` +
             `</svg>`;
    }

    // 二次贝塞尔流动弧线路径（与 ECharts curveness 等价）
    // curveness 越大弧线越弯；正值→逆时针方向偏
    function bezierPath(x1, y1, x2, y2, curveness = 0.3) {
        const mx = (x1 + x2) / 2;
        const my = (y1 + y2) / 2;
        const dx = x2 - x1;
        const dy = y2 - y1;
        const cx = mx - dy * curveness;
        const cy = my + dx * curveness;
        return `M ${x1.toFixed(1)},${y1.toFixed(1)} Q ${cx.toFixed(1)},${cy.toFixed(1)} ${x2.toFixed(1)},${y2.toFixed(1)}`;
    }

    /* ---- 共享地图 tooltip（替代 ECharts tooltip） ---- */
    let _mapTooltipEl = null;
    function getMapTooltip() {
        if (!_mapTooltipEl) {
            _mapTooltipEl = document.createElement("div");
            _mapTooltipEl.className = "map-tooltip";
            _mapTooltipEl.style.cssText = [
                "position:fixed", "z-index:1000",
                "background:rgba(13,20,33,0.95)",
                "border:1px solid #4f8cff", "border-radius:6px",
                "padding:8px 12px", "font-size:12px", "line-height:1.55",
                "color:#e8ecf5", "pointer-events:none",
                "opacity:0", "transition:opacity 0.15s",
                "max-width:280px", "box-shadow:0 4px 12px rgba(0,0,0,0.4)"
            ].join(";");
            document.body.appendChild(_mapTooltipEl);
        }
        return _mapTooltipEl;
    }
    function showMapTooltip(html, evt) {
        const tip = getMapTooltip();
        tip.innerHTML = html;
        tip.style.opacity = "1";
        moveMapTooltip(evt);
    }
    function moveMapTooltip(evt) {
        if (!_mapTooltipEl) return;
        let x = evt.clientX + 12, y = evt.clientY + 12;
        const rect = _mapTooltipEl.getBoundingClientRect();
        if (x + rect.width > window.innerWidth)  x = evt.clientX - rect.width - 12;
        if (y + rect.height > window.innerHeight) y = evt.clientY - rect.height - 12;
        _mapTooltipEl.style.left = x + "px";
        _mapTooltipEl.style.top  = y + "px";
    }
    function hideMapTooltip() {
        if (_mapTooltipEl) _mapTooltipEl.style.opacity = "0";
    }

    // 计算变化
    function changeRatio(startVal, endVal) {
        if (!startVal) return 0;
        return (endVal - startVal) / startVal;
    }

    // 从 groupBy 字典生成 series
    function groupByToSeries(data, groupKey, valueKey, sortKey = null) {
        const groups = {};
        data.forEach(d => {
            const k = d[groupKey];
            if (!groups[k]) groups[k] = [];
            groups[k].push(d[valueKey]);
        });
        return Object.entries(groups).map(([k, v]) => ({
            name: k,
            type: "line",
            data: v,
            smooth: true,
            ...(sortKey ? { sortIndex: sortKey[k] || 0 } : {})
        }));
    }

    return {
        COLORS, BIZTYPE_COLORS, GROUP_COLORS,
        getCommonTheme, initChart, resizeAll,
        fmtNumber, fmtCurrency, fmtPercent, fmtMonth,
        getMonthWindow, pickRepresentativeMonths,
        getMapFrame, createEmployerAnchorMap, getEmployerAnchor, createBuildingPolygonSeries,
        // SVG 地图辅助（方案 D：viewBox 渲染）
        SVG_NS, createBuildingPolygonSvg, createMapSvgSkeleton, bezierPath,
        getMapTooltip, showMapTooltip, moveMapTooltip, hideMapTooltip,
        changeRatio, groupByToSeries
    };
})();
