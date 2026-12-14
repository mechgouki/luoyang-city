"""Water ink for a two-dimensional Luoyang panorama, in R33.9 drawing metres.

Use data(study) for the water-only pass. The two luo_fill polygons are open
paths to be filled without stroke. Never draw the renderer’s closing edges.
Draw the remaining paths with butt caps, not joined across separate source IDs.
Widths express ink footprint only. No hydraulic cross section is asserted.
The title anchors, one optional floating-bridge hypothesis and the unresolved
pairs are separate calls and have no effect on the returned hydrography.
"""
from math import hypot

# Only R33.9 publication strokes. Alternate-model lines are intentionally not
# admitted into the working set, even where they would close a visual break.
_BANKS = ('S26-LUO-NW', 'S26-LUO-SW', 'S26-LUO-NE', 'S26-LUO-SE')
_CANALS = tuple('LW%02d' % n for n in range(1, 11))
_MOATS = tuple('LW11'+s for s in 'abcdef') + tuple('LW12'+s for s in 'abc')
_DITCH = ('YN11-DITCH-E-W-P01', 'YN11-DITCH-E-E-P01')


def _line(segments, key):
    pts = [list(p) for p in segments[key]['world']]
    if len(pts) < 2 or any(len(p) != 2 for p in pts):
        raise ValueError('Missing source geometry for ' + key)
    return pts


def _sample(pts, x):
    """Interpolate inside a single monotone bank, strictly without extension."""
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        if x0 <= x <= x1:
            if x == x0:
                return [x0, y0]
            if x == x1:
                return [x1, y1]
            return [x, y0 + (x - x0) * (y1 - y0) / (x1 - x0)]
    raise ValueError('Outside a source bank')


def _strip(segments, side):
    keys = ['S26-LUO-N'+side, 'S26-LUO-S'+side]
    upper, lower = [_line(segments, k) for k in keys]
    for pts in (upper, lower):
        if not all(p[0] < q[0] for p, q in zip(pts, pts[1:])):
            raise ValueError('Changed bank order')
    lo = max(upper[0][0], lower[0][0])
    hi = min(upper[-1][0], lower[-1][0])
    if lo >= hi:
        raise ValueError('No paired interval for '+side)
    def crop(pts):
        return [_sample(pts, lo)] + [p for p in pts if lo < p[0] < hi] + [_sample(pts, hi)]
    north, south = crop(upper), crop(lower)
    if any(_sample(upper, x)[1] <= _sample(lower, x)[1] for x, y in north + south):
        raise ValueError('Crossed banks')
    return dict(key='LUO-FILL-'+side, points=north+south[::-1], width=0,
                kind='luo_fill', grade='D', source_ids=keys, stroke=False,
                reason='同侧南北岸共同可读的东西区间内晕色。不得将封口描为河岸。')


def data(d):
    """Return two colour fields and 26 separate lines. Only fill luo_fill."""
    if d['frame']['id'] != 'r11-xian1980-source-local-aeqd' or d['frame']['units'] != 'm':
        raise ValueError('Expected R33.9 east-north drawing frame, in drawing metres')
    segments = d['segments']
    items = [_strip(segments, side) for side in 'WE']
    for kind, keys, grade, width, why in (
        ('luo_bank', _BANKS, 'C', 3.2, '图3.6的复原岸缘，按原图断处保留。'),
        ('yi_bank', ('S26-YI-N',), 'C', 5.5, '仅伊水北缘。不描另一岸及伊洛会合处。'),
        ('canal', _CANALS, 'C', 14.0, '图11古渠色笔。宽度仅为制图设定，不标流向。'),
        ('moat', _MOATS, 'C', 15.0, '图11城壕分段。沿城门附近断处不作接续。'),
        ('ditch', _DITCH, 'A', 0.75, '寺东水沟局部图可辨边线。整图套合为候选。')
    ):
        for key in keys:
            if segments[key]['domain'] != 'water':
                raise ValueError(key+' is not a water line')
            # The two strokes near the Qianjin label are separately preserved.
            ink = 6.0 if key in ('LW04', 'LW05') else width
            items.append(dict(key=key, points=_line(segments, key), width=ink,
                              kind=kind, grade=grade, source_ids=[key], reason=why))
    return items


def labels(d):
    """Optional editorial text anchors from R33.9. Not location evidence."""
    return [dict(key='TITLE-'+key, points=[list(position)], text=text, width=0,
                 kind='label', grade='D', source_ids=[key], reason='R33.9 题签位置，仅供排字。')
            for key, text, position in (
                ('S26-LUO-NW','洛水',(-2620,-3515)),
                ('S26-LUO-SE','洛水',(3370,-5675)),
                ('S26-YI-N','伊水北缘',(2025,-6940)),
                ('LW02','长分沟',(-4730,-1460)),
                ('LW04','千金渠标注区',(-2790,644)),
                ('LW10','阳渠',(4540,-458)),
            ) if key in d['segments']]


def hypotheses(d):
    """Optional floating-deck hypothesis. Do not add the two road approaches."""
    key = 'S26-YONG-CROSS'
    return [dict(key=key, points=_line(d['segments'],key), width=17.0,
                 kind='pontoon', grade='C', source_ids=[key],
                 reason='卷三证浮桥。候选过河段取图3.6，桥宽、舟数及桥头未实测。')]


def gaps(d):
    """Evidence-only audit. Supply a pair of independent dots, never an edge."""
    return [dict(key=g['id'], label=g['label'], grade='E', kind='gap_pair',
                 ends=[list(p) for p in g['points']], source_ids=[g['one'],g['two']],
                 drawing_separation=hypot(*(a-b for a,b in zip(*g['points']))),
                 reason=g['note']) for g in d['gaps']]
