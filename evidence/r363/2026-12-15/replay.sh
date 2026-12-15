#!/usr/bin/env bash
# Run from an unpacked copy of this evidence directory.
# REPO points at the R36.3 checkout with _site populated.
set -euo pipefail
: "${REPO:?Set REPO to the checkout with a built _site}"
src=$(pwd)
output=$(mktemp -d)
echo "Reproduction directory $output"
cp -a art "$output/"
mkdir -p "$output"/{qa,work,pub}
cp qa/verify_pixels.py "$output"/qa/
cp "$REPO"/research/places-r363/city.js "$output"/pub/
cd "$output"
input="$REPO/_site/light-r356/master.jpg"
echo "6079a4304cded3b962437f365de06c7a6ef7fba431aeff9e225180115418b901  $input" | sha256sum -c -
bash art/prepare.sh
if [[ -n "${JPEG_PREFIX:-}" ]]; then
 g++ -O3 -std=c++20 -I"$JPEG_PREFIX/include" -I"$JPEG_PREFIX/include/x86_64-linux-gnu" art/splice.cpp "$JPEG_PREFIX/lib/x86_64-linux-gnu/libjpeg.a" -o work/splice
else
 g++ -O3 -std=c++20 art/splice.cpp -ljpeg -o work/splice
fi
work/splice "$input" work/city.jpg
echo "a15ffed896461f2efe12e9d6372c4dc0738f9f3368f19caaa362cf9c5729c082  work/city.jpg" | sha256sum -c -
node art/delta.cjs "$input" work/city.jpg pub
cmp pub/city.dat "$REPO/research/places-r363/city.dat"
sha256sum work/city.jpg pub/city.dat
python qa/verify_pixels.py "$REPO/_site" work/city.jpg
cmp qa/results.json "$src/qa/results.json"
echo 'Original, generated city, delta bytes and pixel record verified.'
