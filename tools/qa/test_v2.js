// Use puppeteer's connect over CDP if possible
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
        // Try using older API with executablePath
        browser = await puppeteer.launch({
            headless: 'new',
            executablePath: resolveBrowserPath(),
            args: [
                '--no-sandbox',
                '--disable-setuid-sandbox',
                '--disable-dev-shm-usage',
                '--disable-gpu'
            ],
            dumpio: true
        });
        console.log('Browser launched');
        const page = await browser.newPage();
        await page.setViewport({ width: 1600, height: 1000 });

        const errors = [];
        page.on('pageerror', err => errors.push('PageError: ' + err.message));
        page.on('console', msg => {
            if (msg.type() === 'error') errors.push('Console: ' + msg.text());
        });

        await page.goto(BASE_URL, { waitUntil: 'networkidle0', timeout: 30000 });
        await new Promise(r => setTimeout(r, 4000));

        if (!fs.existsSync(OUTPUT_DIR)) fs.mkdirSync(OUTPUT_DIR, { recursive: true });

        await page.screenshot({ path: path.join(OUTPUT_DIR, '1_overview.png'), fullPage: true });
        console.log('[1] Overview saved');

        const prosperityValue = await page.$eval('#kpi-prosperity', el => el.textContent);
        console.log('  KPI prosperity:', prosperityValue);

        await page.click('[data-tab="q1"]');
        await new Promise(r => setTimeout(r, 3000));
        await page.screenshot({ path: path.join(OUTPUT_DIR, '2_q1.png'), fullPage: true });
        console.log('[2] Q1 saved');

        await page.click('[data-tab="q2"]');
        await new Promise(r => setTimeout(r, 3000));
        await page.screenshot({ path: path.join(OUTPUT_DIR, '3_q2.png'), fullPage: true });
        console.log('[3] Q2 saved');

        await page.click('[data-tab="q3"]');
        await new Promise(r => setTimeout(r, 3000));
        await page.screenshot({ path: path.join(OUTPUT_DIR, '4_q3.png'), fullPage: true });
        console.log('[4] Q3 saved');

        console.log('\nErrors:', errors.length);
        errors.forEach(e => console.log('  ' + e));
    } catch (e) {
        console.error('Failed:', e.message);
        console.error(e.stack);
    } finally {
        if (browser) await browser.close();
    }
})();
