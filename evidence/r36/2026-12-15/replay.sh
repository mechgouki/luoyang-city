#!/usr/bin/env bash
# Render into a fresh, isolated workspace. No files in the publication are replaced.
set -euo pipefail
root=$(cd "$(dirname "$0")" && pwd)
repo=$(cd "$root/../../.." && pwd)
dst=$(mktemp -d "${TMPDIR:-/tmp}/luoyang-r36.XXXXXX")
echo "Scratch project: $dst"
mkdir -p "$dst"/{work,city/research/axis-r36}
cp -R "$root"/{art,off,input,qa} "$dst"/
cd "$dst"
ln -s "$repo/research/light-r356" city/research/light-r356
page=city/research/axis-r36
cp "$repo"/research/axis-r36/{manifest.json,audit.json,register.json} "$page/"
cat city/research/light-r356/chunks/zoom/drawing.svgz/*.part >input/old.svgz
bash art/materials.sh
bash art/run.sh
bash art/map.sh
python3 - <<'PY'
import hashlib,json
from pathlib import Path
folder=Path('city/research/axis-r36')
expected=json.loads((folder/'manifest.json').read_bytes())
for f in ['axis.jpg','small.jpg','street.jpg','audit.jpg']:
    digest=hashlib.sha256((folder/f).read_bytes()).hexdigest()
    if digest != expected[f]: raise SystemExit(f+' differs from the release. Check rendering environment.')
    print(f,digest,'byte-identical')
PY
python3 qa/verify-axis.py "$page"
python3 qa/verify-street.py "$page/street.jpg"
if [[ "${1:-}" == '--layers' ]];then
    cat city/research/light-r356/chunks/master.jpg/*.part >input/old.jpg
    bash off/layers.sh | tee work/layers.log
    bash off/photos.sh
    node off/build.mjs
    python3 - <<'PY'
from pathlib import Path
import json, hashlib
for n,item in json.loads(Path('qa/exports.json').read_bytes()).items():
    raw=(Path('work/exports')/n).read_bytes()
    if hashlib.sha256(raw).hexdigest()!=item['sha256'] or len(raw)!=item['bytes']: raise SystemExit(n+' re-render differs')
    print(n,item['sha256'],'byte-identical')
PY
    echo "Standalone files: $dst/work/exports"
fi
