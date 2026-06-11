// Test if visualization page loads correctly
const fs = require('fs');
const path = require('path');

const PROJECT_ROOT = path.resolve(__dirname, '..', '..');
const BASE_URL = process.env.VIS_BASE_URL || 'http://localhost:8765/index.html';
const OUTPUT_DIR = path.join(PROJECT_ROOT, 'visualization', 'test_screenshots');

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

(async () => {
    const { default: puppeteer } = await import('puppeteer');
    const browserPath = resolveBrowserPath();
    const browser = await puppeteer.launch({
        headless: true,
        executablePath: browserPath,
        args: ['--no-sandbox', '--disable-setuid-sandbox']
    });
    const page = await browser.newPage();
    await page.setViewport({ width: 1600, height: 1000 });

    // 收集 JS 错误
    const errors = [];
    page.on('pageerror', err => errors.push('PageError: ' + err.message));
    page.on('console', msg => {
        if (msg.type() === 'error') errors.push('Console: ' + msg.text());
    });
    page.on('requestfailed', req => errors.push('RequestFailed: ' + req.url() + ' - ' + req.failure().errorText));

    try {
        await page.goto(BASE_URL, { waitUntil: 'networkidle0', timeout: 30000 });
        await new Promise(r => setTimeout(r, 3000)); // 等待 ECharts 渲染

        if (!fs.existsSync(OUTPUT_DIR)) fs.mkdirSync(OUTPUT_DIR, { recursive: true });

        // 截 Overview
        await page.screenshot({ path: path.join(OUTPUT_DIR, '1_overview.png'), fullPage: true });
        console.log('[1] Overview screenshot saved');

        // 检查 KPI 是否填充
        const prosperityValue = await page.$eval('#kpi-prosperity', el => el.textContent);
        console.log('  KPI prosperity:', prosperityValue);

        // 切到 Q1
        await page.click('[data-tab="q1"]');
        await new Promise(r => setTimeout(r, 3000));
        await page.screenshot({ path: path.join(OUTPUT_DIR, '2_q1_prosperity.png'), fullPage: true });
        console.log('[2] Q1 screenshot saved');

        // 切到 Q2
        await page.click('[data-tab="q2"]');
        await new Promise(r => setTimeout(r, 3000));
        await page.screenshot({ path: path.join(OUTPUT_DIR, '3_q2_residents.png'), fullPage: true });
        console.log('[3] Q2 screenshot saved');

        // 切到 Q3
        await page.click('[data-tab="q3"]');
        await new Promise(r => setTimeout(r, 3000));
        await page.screenshot({ path: path.join(OUTPUT_DIR, '4_q3_employers.png'), fullPage: true });
        console.log('[4] Q3 screenshot saved');

        console.log('\n=== Errors ===');
        if (errors.length === 0) {
            console.log('No errors detected!');
        } else {
            errors.forEach(e => console.log('  ' + e));
        }
    } catch (e) {
        console.error('Test failed:', e.message);
        console.log('\n=== Errors ===');
        errors.forEach(err => console.log('  ' + err));
    } finally {
        await browser.close();
    }
})();
