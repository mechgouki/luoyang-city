#!/usr/bin/env python3
"""复核 3960 × 5280 主图内可见檐口的材质带与定位标识。仅作读图检查。"""
from pathlib import Path
from collections import Counter
from hashlib import sha256
import json
import subprocess
import sys

base = Path(sys.argv[1])
axis = base / 'axis.jpg'
print('SHA-256', sha256(axis.read_bytes()).hexdigest())
registration = json.loads((base / 'register.json').read_text())
audit = json.loads((base / 'audit.json').read_text())
assert registration['dimensions'] == [3960, 5280]
assert registration['crop'] == [6830, 2440, 1650, 2200]
assert len(registration['anchors']) == 15
errors = []
for item in registration['anchors']:
    for i in range(2):
        z = (item['source'][i] - registration['crop'][i]) * 2.4
        errors.append(abs(z - item['pixel'][i]))
assert max(errors) < 0.01
print('15 处参照最大单轴换算差', round(max(errors), 5))
print('16 个审图项目分组', dict(Counter(i['group'] for i in audit['items'])))
assert [i['id'] for i in audit['items']] == [f'{i:02d}' for i in range(1, 17)]
# 观察塔身中段，去掉塔刹和台阶。采用 7 行滑动均值压低瓦沟和檐下木构造成的细线干扰。
x0, y0, w, h = 775, 3990, 42, 560
raw = subprocess.check_output(['magick', str(axis), '-crop', f'{w}x{h}+{x0}+{y0}',
                              '+repage', '-depth', '8', 'rgb:-'])
assert len(raw) == 3 * w * h
d = []
for y in range(h):
    row = raw[y * w * 3:(y + 1) * w * 3]
    d.append((sum(row[0::3]) - sum(row[2::3])) / w)
avg = [sum(d[i-3:i+4]) / 7 for i in range(3, h - 3)]
for threshold in [20, 22, 24]:
    intervals = []
    start = None
    for i, value in enumerate(avg + [999], y0 + 3):
        if value < threshold and start is None:
            start = i
        if value >= threshold and start is not None:
            if i - start >= 10:
                intervals.append([start, i-1])
            start = None
    print(f'阈值 {threshold}，共 {len(intervals)} 道冷灰带，行号范围为', intervals)
    assert len(intervals) == len(registration['eaves']) == 9
    offsets = [round(p[1] - segment[1], 2)
               for p, segment in zip(registration['eaves'], reversed(intervals))]
    print('自下而上的檐口标识与灰带下沿 y 值之差', offsets)
