"""Rebuild the exact print-ready R35.4 PDF without storing a second set of JPEGs."""
import argparse
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1] / 'research' / 'seasons-r354'


def images():
    for folder, keys in [('art', '01 02 03 04 05 06 field'), ('prior', '03 04 05 06')]:
        for key in keys.split():
            path = f'{folder}/{key}.jpg'
            yield b'<<R354_SOURCE:' + path.encode('ascii') + b'>>', (ROOT / path).read_bytes()


def pack(raw):
    for tag, image in images():
        assert tag not in raw and raw.count(image) == 1, tag
        raw = raw.replace(image, tag)
    return raw


def unpack(layout):
    for tag, image in images():
        assert layout.count(tag) == 1, tag
        layout = layout.replace(tag, image)
    return layout


def book():
    return unpack((ROOT / 'atlas.layout').read_bytes())


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--pack', action='store_true', help='Freeze a freshly printed atlas.pdf.')
    args = parser.parse_args()
    target = ROOT / 'atlas.pdf'
    if args.pack:
        raw = target.read_bytes()
        compact = pack(raw)
        assert unpack(compact) == raw
        (ROOT / 'atlas.layout').write_bytes(compact)
    else:
        target.write_bytes(book())
