// Static test - verify all JSON data files are valid and accessible
const http = require('http');
const fs = require('fs');
const path = require('path');

const PROJECT_ROOT = path.resolve(__dirname, '..', '..');
const VIS_DIR = path.join(PROJECT_ROOT, 'visualization');
const BASE_URL = process.env.VIS_BASE_URL || 'http://localhost:8765';

const dataFiles = [
    'employers.json', 'employer_monthly.json', 'employer_monthly_meta.json',
    'employer_radar.json', 'city_financial.json', 'resident_monthly.json',
    'resident_groups.json', 'city_balance.json', 'financial_status_dist.json',
    'resident_balance.json', 'job_transitions.json', 'flow_edges.json',
    'map_bounds.json', 'commercial_buildings.json', 'top_prosperity.json',
    'bottom_prosperity.json', 'group_summary.json', 'transition_summary.json',
    'city_overview.json'
];

async function checkFile(name) {
    return new Promise((resolve, reject) => {
        http.get(`${BASE_URL}/data/${name}`, (res) => {
            let data = '';
            res.on('data', chunk => data += chunk);
            res.on('end', () => {
                try {
                    const json = JSON.parse(data);
                    console.log(`OK  ${name.padEnd(35)} ${json.length !== undefined ? json.length + ' records' : (Object.keys(json).length + ' keys')}`);
                    resolve();
                } catch (e) {
                    console.log(`ERR ${name}: ${e.message}`);
                    reject(e);
                }
            });
        }).on('error', err => {
            console.log(`ERR ${name}: ${err.message}`);
            reject(err);
        });
    });
}

(async () => {
    console.log('=== 数据文件 HTTP 访问测试 ===');
    for (const f of dataFiles) {
        try {
            await checkFile(f);
        } catch (e) {}
    }
    console.log('\n=== 静态文件测试 ===');
    ['index.html', 'css/style.css', 'js/main.js', 'js/data.js', 'js/utils.js',
     'js/q1_prosperity.js', 'js/q2_residents.js', 'js/q3_employers.js', 'js/overview.js'].forEach(f => {
        const p = path.join(VIS_DIR, f);
        if (fs.existsSync(p)) {
            const size = fs.statSync(p).size;
            console.log(`OK  ${f.padEnd(30)} ${(size/1024).toFixed(1)} KB`);
        } else {
            console.log(`MISS ${f}`);
        }
    });
})();
