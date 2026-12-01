"""Fit the published city schematic to R18 for comparative display. No field control."""
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "research/roads-water-r24/regional.json"
PLAN = ROOT / "research/homepage-plan-r18/plan.json"


def fit_symbols(controls):
    """Orientation-preserving least squares after reversing the image y-axis."""
    used = [p for p in controls if p['use'] == 'fit']
    x, y, u, v = (sum(column) / len(used) for column in zip(
        *((p['point'][0], -p['point'][1], *p['world']) for p in used)))
    centered = [(p['point'][0]-x, -p['point'][1]-y, p['world'][0]-u, p['world'][1]-v)
                for p in used]
    denominator = sum(s*s+t*t for s, t, _, _ in centered)
    a = sum(s*m+t*n for s,t,m,n in centered)/denominator
    b = sum(s*n-t*m for s,t,m,n in centered)/denominator
    return a, b, u-a*x+b*y, v-b*x-a*y


def apply_fit(point, params):
    x, y = point
    a, b, tx, ty = params
    return [round(a*x+b*y+tx, 2), round(b*x-a*y+ty, 2)]


def update(data):
    features = {f['id']:f for f in json.loads(PLAN.read_text())['features']}
    controls = data['controls']
    for c in controls:
        c['world'] = features[c['feature_id']]['geometry']['coordinates']
    params = fit_symbols(controls)
    fit = data['fit']
    fit['coefficients'] = list(params)
    fit['scale_m_per_px'] = math.hypot(*params[:2])
    for c in controls:
        c['fitted_world'] = apply_fit(c['point'], params)
        c['residual_m'] = round(math.dist(c['world'],c['fitted_world']), 1)
    for use in ('fit','holdout'):
        residuals=[c['residual_m'] for c in controls if c['use']==use]
        fit[use+'_rms_m'] = round(math.sqrt(sum(x*x for x in residuals)/len(residuals)), 1)
    for s in data['segments']:
        s['world_points'] = [apply_fit(p, params) for p in s['points']]
    return data


if __name__ == '__main__':
    original = json.loads(OUT.read_text())
    OUT.write_text(json.dumps(update(original), indent=2, ensure_ascii=False)+'\n')
