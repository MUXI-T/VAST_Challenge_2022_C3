"""检查关键截图的尺寸和内容是否正确"""
import os
from PIL import Image
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
OUTPUT_DIR = PROJECT_ROOT / "visualization" / "screenshots"

KEYS = ['q1-map-basemap', 'q3-flowmap-basemap', 'overview-trend']
for k in KEYS:
    p = OUTPUT_DIR / f'{k}.png'
    if p.exists():
        img = Image.open(p)
        print(f'{k}: {img.size}, ratio={img.size[0]/img.size[1]:.3f}')
    else:
        print(f'{k}: missing')

print()
print('BaseMap.png 原始比例: 1076/1144 = 0.940 (H/W)')
print('地图截图若比例接近 0.94 -> 正确')
print('地图截图若比例接近 1.99 (758/360*...) -> 仍是压扁')
