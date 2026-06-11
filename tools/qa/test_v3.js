// Use puppeteer to test the visualization page
const puppeteer = require('puppeteer');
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
    let browser;
    try {
        browser = await puppeteer.launch({
            headless: 'shell',
            executablePath: resolveBrowserPath(),
            args: ['--no-sandbox', '--disable-setuid-sandbox', '--disable-dev-shm-usage', '--disable-gpu']
        });
        const page = await browser.newPage();
        await page.setViewport({ width: 1600, height: 1000 });
        const errors = [];
        page.on('pageerror', err => errors.push('PageError: ' + err.message));
        page.on('console', msg => {
            if (msg.type() === 'error') errors.push('Console: ' + msg.text());
        });
        page.on('requestfailed', req => errors.push('RequestFailed: ' + req.url() + ' - ' + req.failure().errorText));

        await page.goto(BASE_URL, { waitUntil: 'networkidle0', timeout: 30000 });
        await new Promise(r => setTimeout(r, 4000));

        if (!fs.existsSync(OUTPUT_DIR)) fs.mkdirSync(OUTPUT_DIR, { recursive: true });

        // 截总览
        await page.screenshot({ path: path.join(OUTPUT_DIR, '1_overview.png'), fullPage: true });
        console.log('[1] Overview saved');

        // 检查 KPI 数值
        const prosperityValue = await page.$eval('#kpi-prosperity', el => el.textContent);
        const employerCount = await page.$eval('#stat-employers', el => el.textContent);
        console.log('  KPI prosperity:', prosperityValue, '/ employerCount:', employerCount);

        // Q1
        await page.click('[data-tab="q1"]');
        await new Promise(r => setTimeout(r, 4000));
        await page.screenshot({ path: path.join(OUTPUT_DIR, '2_q1.png'), fullPage: true });
        console.log('[2] Q1 saved');

        // Q2
        await page.click('[data-tab="q2"]');
        await new Promise(r => setTimeout(r, 4000));
        await page.screenshot({ path: path.join(OUTPUT_DIR, '3_q2.png'), fullPage: true });
        console.log('[3] Q2 saved');

        // Q3
        await page.click('[data-tab="q3"]');
        await new Promise(r => setTimeout(r, 4000));
        await page.screenshot({ path: path.join(OUTPUT_DIR, '4_q3.png'), fullPage: true });
        console.log('[4] Q3 saved');

        console.log('\n=== Errors ===');
        if (errors.length === 0) console.log('  No errors detected!');
        else errors.forEach(e => console.log('  ' + e));
    } catch (e) {
        console.error('Failed:', e.message);
        console.error(e.stack);
    } finally {
        if (browser) await browser.close();
    }
})();
