import json
from pathlib import Path

DATA_PATH = Path(__file__).resolve().parent / "data" / "employers.json"

with DATA_PATH.open("r", encoding="utf-8") as f:
    data = json.load(f)

xs = [d['pixelX'] for d in data if d.get('pixelX') is not None]
ys = [d['pixelY'] for d in data if d.get('pixelY') is not None]
print('X range:', min(xs), max(xs))
print('Y range:', min(ys), max(ys))
print('Sample:')
for d in data[:5]:
    print(f"  E{d['employerId']}: ({d['pixelX']}, {d['pixelY']}), type={d['businessType']}")
