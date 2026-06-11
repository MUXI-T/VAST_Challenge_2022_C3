/* ============================================
   主控制器 - Tab 切换与全局初始化
   ============================================ */

const App = (() => {
    let initialized = {};

    async function init() {
        // Tab 切换
        const tabBtns = document.querySelectorAll(".tab-btn");
        const tabPanels = document.querySelectorAll(".tab-panel");

        const activate = async (target) => {
            tabBtns.forEach(b => b.classList.remove("active"));
            tabPanels.forEach(p => p.classList.remove("active"));

            const btn = Array.from(tabBtns).find(b => b.dataset.tab === target);
            if (btn) btn.classList.add("active");
            document.getElementById("panel-" + target).classList.add("active");

            // 加载对应 tab 数据
            if (!initialized[target]) {
                initialized[target] = true;
                const data = await DataStore.loadAll();
                switch (target) {
                    case "overview": await Overview.render(data); break;
                    case "q1": await Q1Prosperity.render(data); break;
                    case "q2": await Q2Residents.render(data); break;
                    case "q3": await Q3Employers.render(data); break;
                }
            }
        };

        tabBtns.forEach(btn => {
            btn.addEventListener("click", () => activate(btn.dataset.tab));
        });

        // 默认从 URL hash 决定，或加载总览
        const initialTab = (window.location.hash || "#overview").replace("#", "");
        await activate(initialTab);
    }

    return { init };
})();

document.addEventListener("DOMContentLoaded", () => {
    App.init().catch(err => {
        console.error("Failed to initialize app:", err);
        document.body.innerHTML = `<div style="padding:40px;color:#f87171">
            <h2>数据加载失败</h2>
            <p>请通过 HTTP 服务器访问此页面（如 <code>python -m http.server</code>），而非直接打开 HTML 文件。</p>
            <pre>${err.message}</pre>
        </div>`;
    });
});
