set -eu
export OMP_NUM_THREADS=3
mkdir -p work/layers work/exports
g++ -std=c++17 -O3 -fopenmp off/cut.cpp -o work/parts
work/parts | magick -size 840x840 -depth 8 RGBA:- -strip work/layers/spire.png
sed 's/    v=upper(v,x,y);/    \/\/ Separate tower in off\/cut.cpp./' art/compose.cpp >work/under.cpp
g++ -std=c++17 -O3 -fopenmp work/under.cpp -o work/under
work/under | magick -size 3960x5280 -depth 8 RGB:- -unsharp 0x0.7+0.42+0.009 -sampling-factor 4:2:0 -quality 89 work/layers/under.jpg
magick work/layers/under.jpg work/layers/spire.png -geometry +144+3840 -composite -crop 820x1100+400+3893 +repage -resize 388 work/retower.jpg
magick work/layers/under.jpg -crop 820x1100+400+3893 +repage -resize 388 work/buddha.jpg
magick -size 3960x5280 -depth 8 RGB:work/axis.rgb -unsharp 0x0.7+0.40+0.01 -sampling-factor 4:4:4 -quality 94 work/exports/R36.2-宫城与御道.jpg
magick work/exports/R36.2-宫城与御道.jpg -resize 1020x1360 -unsharp 0x0.55+0.36+0.024 -quality 84 work/exports/R36.2-预览.jpg
inkscape work/map.svg -w 7680 -o work/audit-labels.png 2>work/audit-label.log
magick input/old.jpg -resize 7680x4320 -modulate 93,78,100 work/audit-labels.png -composite -sampling-factor 4:2:0 -quality 90 work/exports/R36.1-全城审图.jpg
identify -ping -format "%f %wx%h %b\n" work/exports/R36*.jpg
