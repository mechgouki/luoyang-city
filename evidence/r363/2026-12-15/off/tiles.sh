#!/usr/bin/env bash
set -euo pipefail
root=work/R36.3
mkdir -p "$root"/tiles
magick -define jpeg:size=3840x2160 work/city.jpg -resize '3840x2160!' -strip -quality 91 "$root"/overview.jpg
magick "$root"/overview.jpg -resize '1920x1080!' -quality 86 "$root"/locator.jpg
# One full iMCU of context on each interior boundary for chroma upsampling.
for ((row=0; row<5; row++)); do
 for ((col=0; col<8; col++)); do
  x=$((1920*col)); y=$((1728*row))
  l=$((x-(col>0)*16)); t=$((y-(row>0)*16))
  w=$((1920+(col>0)*16+(col<7)*16)); h=$((1728+(row>0)*16+(row<4)*16))
  jpegtran -copy none -crop "$w"x"$h"+"$l"+"$t" -outfile "$root/tiles/$row$col.jpg" work/city.jpg
 done
done
