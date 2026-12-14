#!/bin/sh
# Invoke from the directory containing city/, assets/ and original/.
set -eu
d=city/research/light-r356/finish
mkdir -p render work/tiles
sh "$d/masks.sh"
sh "$d/materials.sh"
export OMP_NUM_THREADS=6 MAGICK_MEMORY_LIMIT=2700MiB MAGICK_THREAD_LIMIT=2
g++ -std=c++17 -O3 -fopenmp -ffp-contract=off "$d/paint.cpp" -o work/paint
g++ -std=c++17 -O3 -fopenmp "$d/tiles.cpp" -o work/tiles-bin -l:libwebp.so.7
./work/paint >work/full.rgb
./work/tiles-bin work/tiles 52 <work/full.rgb
magick -size 15360x8640 -depth 8 RGB:work/full.rgb -sampling-factor 4:2:0 -quality 74 work/final.jpg
magick -size 15360x8640 -depth 8 RGB:work/full.rgb -filter Lanczos -resize 3840x2160\! \
  -unsharp 0x.6+.44+.016 -sampling-factor 4:2:0 -quality 81 -write work/preview.jpg \
  -resize 1920x1080\! -unsharp 0x.7+.5+.012 -quality 80 work/mobile.jpg
