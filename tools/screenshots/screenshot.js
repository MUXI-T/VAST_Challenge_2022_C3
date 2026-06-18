// 截图脚本 - 策略：全页截图 + 裁剪
const fs = require('fs');
const path = require('path');

const PROJECT_ROOT = path.resolve(__dirname, '..', '..');
const VIS_DIR = path.join(PROJECT_ROOT, 'visualization');
const BASE_URL = process.env.VIS_BASE_URL || 'http://localhost:8765/index.html';

function resolveBrowserPath() {
    const candidates = [
        process.env.PUPPETEER_EXECUTABLE_PATH,
        process.env.BROWSER_EXECUTABLE_PATH,
        'C:\\Program Files (x86)\\Microsoft\\Edge\\Application\\msedge.exe',
        'C:\\Program Files\\Microsoft\\Edge\\Application\\msedge.exe',
        'C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe'
    ].filter(Boolean);
    return candidates.find(p => fs.existsSync(p));
}

const BROWSER_PATH = resolveBrowserPath();
const OUTPUT_DIR = path.join(VIS_DIR, 'screenshots');

if (!fs.existsSync(OUTPUT_DIR)) fs.mkdirSync(OUTPUT_DIR, { recursive: true });

const chartIds = [
    { panel: 'q1', id: 'chart-q1-top', name: 'q1-top15' },
    { panel: 'q1', id: 'chart-q1-bottom', name: 'q1-bottom15' },
    { panel: 'q1', id: 'chart-q1-quadrant', name: 'q1-quadrant' },
    { panel: 'q1', id: 'chart-q1-biztype', name: 'q1-biztype' },
    { panel: 'q1', id: 'chart-q1-map', name: 'q1-map-basemap' },
    { panel: 'q1', id: 'chart-q1-radar', name: 'q1-radar' },
    { panel: 'q2', id: 'chart-q2-cityfinance', name: 'q2-cityfinance' },
    { panel: 'q2', id: 'chart-q2-ratio', name: 'q2-ratio' },
    { panel: 'q2', id: 'chart-q2-group', name: 'q2-group' },
    { panel: 'q2', id: 'chart-q2-groupscatter', name: 'q2-groupscatter' },
    { panel: 'q2', id: 'chart-q2-balance', name: 'q2-balance' },
    { panel: 'q2', id: 'chart-q2-status', name: 'q2-status' },
    { panel: 'q2', id: 'chart-q2-vulnerable', name: 'q2-vulnerable' },
    { panel: 'q3', id: 'chart-q3-flowmap', name: 'q3-flowmap-basemap' },
    { panel: 'q3', id: 'chart-q3-healthscatter', name: 'q3-healthscatter' },
    { panel: 'q3', id: 'chart-q3-monthflow', name: 'q3-monthflow' },
    { panel: 'q3', id: 'chart-q3-healthrank', name: 'q3-healthrank' },
    { panel: 'q3', id: 'chart-q3-transitiontype', name: 'q3-transitiontype' },
    { panel: 'q3', id: 'chart-q3-transitiontime', name: 'q3-transitiontime' },
    { panel: 'q3', id: 'chart-q3-healthboxplot', name: 'q3-healthboxplot' },
    { panel: 'overview', id: 'chart-overview-trend', name: 'overview-trend' },
    { panel: 'overview', id: 'chart-overview-biztype', name: 'overview-biztype' }
];

async function run() {
    const { default: puppeteer } = await import('puppeteer-core');
    if (!BROWSER_PATH) {
        throw new Error('No browser executable found. Set PUPPETEER_EXECUTABLE_PATH or BROWSER_EXECUTABLE_PATH.');
    }
    const browser = await puppeteer.launch({
        executablePath: BROWSER_PATH,
        headless: 'new',
        args: ['--no-sandbox', '--disable-setuid-sandbox', '--disable-dev-shm-usage', '--disable-gpu']
    });

    const page = await browser.newPage();
    await page.setViewport({ width: 1600, height: 1000, deviceScaleFactor: 1 });

    // 收集每个图表在 PAGE 坐标（绝对坐标）中的 bounding box
    const boxes = {};  // name -> { x, y, w, h }

    for (const c of chartIds) {
        try {
            // 用 cache-buster 强制页面重新加载（避免仅 hash 变化导致的不重载）
            const url = `${BASE_URL}?_t=${Date.now()}#${c.panel}`;
            await page.goto(url, { waitUntil: 'networkidle0', timeout: 30000 });
            await new Promise(r => setTimeout(r, 8000));

            // 获取 chart-box 的 page 坐标（getBoundingClientRect + scrollY）
            const boxInfo = await page.evaluate((id) => {
                const dom = document.getElementById(id);
                if (!dom) return null;
                const box = dom.closest('.chart-box');
                if (!box) return null;
                const r = box.getBoundingClientRect();
                return {
                    x: r.x + window.pageXOffset,
                    y: r.y + window.pageYOffset,
                    w: r.width,
                    h: r.height
                };
            }, c.id);
            if (boxInfo) {
                boxes[c.name] = boxInfo;
            }
        } catch (e) {
            console.log(`  ERR ${c.name}: ${e.message}`);
        }
    }

    // 把 box 信息保存为 JSON 供后续 Python 脚本使用
    fs.writeFileSync(path.join(VIS_DIR, 'chart_boxes.json'), JSON.stringify(boxes, null, 2));
    console.log(`Saved ${Object.keys(boxes).length} box positions to chart_boxes.json`);

    // 重新做整页截图（确保 fresh data）
    console.log('\n=== 截图整页 ===');
    for (const panelName of ['overview', 'q1', 'q2', 'q3']) {
        try {
            const url = `${BASE_URL}?_t=${Date.now()}#${panelName}`;
            await page.goto(url, { waitUntil: 'networkidle0', timeout: 30000 });
            await new Promise(r => setTimeout(r, 8000));
            // 获取页面真实高度并设置视口
            const docHeight = await page.evaluate(() => document.documentElement.scrollHeight);
            await page.setViewport({ width: 1600, height: docHeight, deviceScaleFactor: 1 });
            await new Promise(r => setTimeout(r, 1500));
            const filePath = path.join(OUTPUT_DIR, `${panelName}-full.png`);
            await page.screenshot({ path: filePath, fullPage: true });
            console.log(`  saved: ${panelName}-full.png  (docHeight=${docHeight})`);
            await page.setViewport({ width: 1600, height: 1000, deviceScaleFactor: 1 });
        } catch (e) {
            console.log(`  ERR ${panelName}: ${e.message}`);
        }
    }

    await browser.close();
    console.log('\nAll done!');
}

run().catch(e => { console.error('Fatal:', e); process.exit(1); });
