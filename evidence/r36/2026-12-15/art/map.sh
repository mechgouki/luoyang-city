set -eu
node art/map.mjs
inkscape work/map.svg -w 3840 --export-filename=work/map.png 2>work/ink-map.log
magick city/research/light-r356/preview.jpg -modulate 93,78,100 work/map.png -composite -depth 8 -sampling-factor 4:2:0 -quality 88 city/research/axis-r36/audit.jpg
magick city/research/axis-r36/audit.jpg -resize 1280 work/audit-preview.jpg
