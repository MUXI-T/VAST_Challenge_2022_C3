"""分析截图：检查散点是否在地图内（不是空白处）"""
from PIL import Image
import numpy as np
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
SCREENSHOT_DIR = PROJECT_ROOT / "visualization" / "screenshots"

# Q1 map: 红色 (>=0.55=绿 0.4-0.55=黄 <0.4=红) 散点
# 我们关心所有彩色点的分布是否覆盖整张图（而不是集中在底部/顶部）
img = Image.open(SCREENSHOT_DIR / "q1-map-basemap.png").convert('RGB')
arr = np.array(img)
H, W, _ = arr.shape
print(f'Q1-map: {W}x{H}')

# 找到彩色像素（非暗色背景 #1a2540/2a3550）
# 红色 #f87171, 黄色 #fbbf24, 绿色 #4ade80
mask_red = (arr[:,:,0] > 200) & (arr[:,:,1] < 150) & (arr[:,:,2] < 150)
mask_yellow = (arr[:,:,0] > 200) & (arr[:,:,1] > 150) & (arr[:,:,2] < 100)
mask_green = (arr[:,:,0] < 150) & (arr[:,:,1] > 200) & (arr[:,:,2] < 150)
mask_all = mask_red | mask_yellow | mask_green

if mask_all.sum() > 0:
    ys, xs = np.where(mask_all)
    print(f'  散点像素数: {len(ys)}')
    print(f'  X 范围: {xs.min()} - {xs.max()} (相对 {W})')
    print(f'  Y 范围: {ys.min()} - {ys.max()} (相对 {H})')
    print(f'  X 比例: {xs.min()/W:.2f} - {xs.max()/W:.2f}')
    print(f'  Y 比例: {ys.min()/H:.2f} - {ys.max()/H:.2f}')
    # 如果 Y 比例集中在 0.0-0.2 或 0.8-1.0 区域，则不对齐
    if ys.min()/H < 0.15 or ys.max()/H > 0.85:
        print('  ⚠️  散点 Y 范围可能过于极端，需要检查')
    else:
        print('  ✅ 散点 Y 分布看起来在合理范围')

# Q3 flowmap: 蓝色线 #4f8cff
print()
img2 = Image.open(SCREENSHOT_DIR / "q3-flowmap-basemap.png").convert('RGB')
arr2 = np.array(img2)
H2, W2, _ = arr2.shape
print(f'Q3-flowmap: {W2}x{H2}')

# 蓝色 #4f8cff (R=79, G=140, B=255) + 浅蓝节点
mask_blue = (arr2[:,:,2] > 200) & (arr2[:,:,0] < 150) & (arr2[:,:,1] < 200)
# 白色 #fff (高亮节点) 透明叠加不算

if mask_blue.sum() > 0:
    ys, xs = np.where(mask_blue)
    print(f'  蓝色像素数: {len(ys)}')
    print(f'  X 范围: {xs.min()} - {xs.max()} (相对 {W2})')
    print(f'  Y 范围: {ys.min()} - {ys.max()} (相对 {H2})')
    if len(ys) > 100:
        print('  ✅ Q3 有流动线显示')
    else:
        print('  ⚠️  Q3 流动线非常少')
else:
    print('  ❌ Q3 没有任何蓝色像素（流动线未显示）')
