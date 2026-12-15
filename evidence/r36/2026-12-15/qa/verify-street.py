#!/usr/bin/env python3
"""北魏洛阳原幅局部复核。运行 python verify-street.py 原图.jpg 或 python verify-street.py street.jpg，需 ImageMagick 7。"""
import math
import statistics as stats
import subprocess
import sys
from pathlib import Path


def read_plane(path):
    if path.suffix == '.g':
        data = path.read_bytes()
    else:
        data = subprocess.check_output(['magick', str(path), '-depth', '8', '-colorspace', 'gray', 'gray:-'])
    if len(data) == 15360 * 8640:
        return data, False
    if len(data) == 756 * 2570:
        return Street(data), True
    raise ValueError('需提供 15360 × 8640 全城原图、756 × 2570 街道裁片或同尺寸 8 位灰度平面')


class Street:
    # 只换算坐标。视口、取样点数和双线性插值均沿用旧幅检验。
    def __init__(self, data):
        self.data = data

    def __getitem__(self, index):
        j, i = divmod(index, 15360)
        x, y = i - 7260, j - 4510
        if not (0 <= x < 756 and 0 <= y < 2570):
            raise IndexError('超出局部画幅')
        return self.data[y * 756 + x]


def sample(data, x, y):
    i, j = int(x), int(y)
    u, v = x - i, y - j
    k = j * 15360 + i
    return ((1 - u) * data[k] + u * data[k + 1]) * (1 - v) + ((1 - u) * data[k + 15360] + u * data[k + 15361]) * v


def avenue(data, start, stop, offset=0):
    # 按旧画稿的纵道投影换算，左右各取半宽的 0.55，避开幅外相邻院落。
    samples = []
    for row in range(start, stop):
        y = row + offset
        x = 7664.32 - (y - 4311.36) * .026
        t = min(1, max(0, (6390 - y) / 1640))
        w = 53 + 36 * t * t * (3 - 2 * t)
        samples.extend(sample(data, x + w * i / 60, y) for i in range(-33, 34))
    return samples


def step_stat(data, x0, x1, y):
    def m(row):
        start = row * 15360
        return stats.mean(abs(data[start + x] - data[start + x - 15360]) for x in range(x0, x1))
    delta = m(y)
    base = stats.median(m(i) for i in range(y - 40, y + 41) if i != y)
    print(f'第 {y} 行，x 在 [{x0}, {x1})，行差 {delta:.2f}，邻域中位数 {base:.2f}，比值 {delta / base:.2f}')


def water(data, x, y):
    values = [data[j * 15360 + i] for j in range(y, y + 68) for i in range(x, x + 170)]
    print(f'({x}, {y}) 起 170 × 68，灰度标准差 {stats.pstdev(values):.2f}')


def district(data, start, end):
    def grab(x, y):
        return [data[j * 15360 + i] for j in range(y, y + 56) for i in range(x, x + 96)]
    reference = grab(*start)
    r = stats.correlation(reference, grab(*end))
    off = stats.correlation(reference, grab(end[0] + 17, end[1]))
    print(f'宅院 {start} 与 {end}，96 × 56 直接对照 r={r:.4f}，后者右移 17 px 则 r={off:.4f}')


def main():
    data, cropped = read_plane(Path(sys.argv[1]))
    ref = avenue(data, 4780, 5020)
    for d in [0, -23, 23, 64]:
        offset = 1130 / .815 + d
        duplicate = avenue(data, 4780, 5020, offset)
        print(f'铜驼街纵偏移 {offset:.3f} px，灰度相关系数 {stats.correlation(ref, duplicate):.4f}')
    step_stat(data, 7550, 7765, 5037)
    step_stat(data, 7550, 7685, 6424)
    if cropped:
        return
    water(data, 8960, 2310)
    water(data, 5050, 7220)
    for a, b in [
        ((10479, 4365), (1581, 4182)),
        ((5774, 3463), (2881, 1917)),
        ((7303, 2251), (1352, 1897)),
        ((12324, 3677), (2357, 2406)),
    ]:
        district(data, a, b)


if __name__ == '__main__':
    main()
