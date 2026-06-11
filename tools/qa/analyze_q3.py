"""更细致地分析 Q3 流动线"""
from PIL import Image
import numpy as np
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
IMG_PATH = PROJECT_ROOT / "visualization" / "screenshots" / "q3-flowmap-basemap.png"

img = Image.open(IMG_PATH).convert('RGB')
arr = np.array(img)
H, W, _ = arr.shape
print(f'Q3-flowmap: {W}x{H}')

# 统计所有非暗背景的彩色像素
# 暗背景是 #1a2540 (26, 37, 64) 或类似的深色
brightness = arr.sum(axis=2)
mask_bright = brightness > 200  # 不是黑色
print(f'明亮像素数: {mask_bright.sum()} / {H*W}')

# 检查蓝色调（流动线）#4f8cff
r, g, b = arr[:,:,0], arr[:,:,1], arr[:,:,2]
mask_blue = (b > 200) & (b > r + 30) & (b > g + 30)
# 绿色调（流动线 count>1）#4ade80
mask_green = (g > 200) & (g > r + 30) & (g > b + 30)
# 白色（节点） #fff
mask_white = (r > 200) & (g > 200) & (b > 200)

print(f'蓝色像素: {mask_blue.sum()}, 绿色: {mask_green.sum()}, 白色: {mask_white.sum()}')

# 找蓝色线的分布
for name, m in [('blue', mask_blue), ('green', mask_green), ('white', mask_white)]:
    if m.sum() > 0:
        ys, xs = np.where(m)
        print(f'  {name}: Y={ys.min()}-{ys.max()} (rel: {ys.min()/H:.2f}-{ys.max()/H:.2f}), X={xs.min()}-{xs.max()} (rel: {xs.min()/W:.2f}-{xs.max()/W:.2f})')

# 还要排除 chart-title 区域（最上面 50px）和 chart-box padding
print()
print('排除 chart-title 区域后：')
mask_blue_in_canvas = mask_blue.copy()
mask_blue_in_canvas[:60, :] = False  # 排除标题区
if mask_blue_in_canvas.sum() > 0:
    ys, xs = np.where(mask_blue_in_canvas)
    print(f'  蓝线在 canvas 内: Y={ys.min()}-{ys.max()}, X={xs.min()}-{xs.max()}, 像素数={mask_blue_in_canvas.sum()}')
else:
    print('  ⚠️  canvas 内没有蓝色像素')

mask_green_in_canvas = mask_green.copy()
mask_green_in_canvas[:60, :] = False
if mask_green_in_canvas.sum() > 0:
    ys, xs = np.where(mask_green_in_canvas)
    print(f'  绿线在 canvas 内: Y={ys.min()}-{ys.max()}, X={xs.min()}-{xs.max()}, 像素数={mask_green_in_canvas.sum()}')
else:
    print('  ⚠️  canvas 内没有绿色像素')
