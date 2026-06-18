"""基于 chart_boxes.json 从全页截图裁剪出每个图表的单独图片"""
import json
from PIL import Image
import os
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
OUTPUT_DIR = PROJECT_ROOT / "visualization" / "screenshots"
BOX_FILE = PROJECT_ROOT / "visualization" / "chart_boxes.json"

# chart_name -> full-page png
CHART_TO_PANEL = {
    'q1-top15': 'q1', 'q1-bottom15': 'q1', 'q1-quadrant': 'q1', 'q1-biztype': 'q1',
    'q1-map-basemap': 'q1', 'q1-radar': 'q1',
    'q2-cityfinance': 'q2', 'q2-ratio': 'q2', 'q2-group': 'q2', 'q2-groupscatter': 'q2',
    'q2-balance': 'q2', 'q2-status': 'q2', 'q2-vulnerable': 'q2',
    'q3-flowmap-basemap': 'q3', 'q3-healthscatter': 'q3', 'q3-monthflow': 'q3',
    'q3-healthrank': 'q3', 'q3-transitiontype': 'q3', 'q3-transitiontime': 'q3',
    'q3-healthboxplot': 'q3',
    'overview-trend': 'overview', 'overview-biztype': 'overview',
}

with BOX_FILE.open("r", encoding='utf-8') as f:
    boxes = json.load(f)

panel_pages = {}
for panel in ['overview', 'q1', 'q2', 'q3']:
    p = OUTPUT_DIR / f'{panel}-full.png'
    if p.exists():
        panel_pages[panel] = Image.open(p)

for name, box in boxes.items():
    panel = CHART_TO_PANEL.get(name)
    if not panel or panel not in panel_pages:
        print(f'SKIP {name}: no full page for {panel}')
        continue
    img = panel_pages[panel]
    x, y, w, h = int(box['x']), int(box['y']), int(box['w']), int(box['h'])
    crop = img.crop((x, y, x + w, y + h))
    out = OUTPUT_DIR / f'{name}.png'
    crop.save(out, optimize=True)
    print(f'  saved: {name}.png  ({w}x{h})')

print('Done.')
