set -eu
q=city/research/axis-r36
g++ -O3 -Wno-unknown-pragmas -fopenmp -std=c++17 -Wall -Wextra art/compose.cpp -o work/compose
export OMP_NUM_THREADS=4
work/compose street | magick -size 756x2570 -depth 8 RGB:- -unsharp 0x0.65+0.34+0.01 -quality 93 "$q/street.jpg"
work/compose >work/axis.rgb
magick -size 3960x5280 -depth 8 RGB:work/axis.rgb -unsharp 0x0.7+0.42+0.009 -sampling-factor 4:2:0 -quality 90 "$q/axis.jpg"
magick "$q/axis.jpg" -resize 1350x1800 -unsharp 0x0.61+0.29+0.02 -sampling-factor 4:2:0 -quality 85 "$q/small.jpg"
magick "$q/small.jpg" -resize 930 work/central.jpg
magick "$q/axis.jpg" -crop 720x937+467+3890 +repage work/plot.jpg
magick "$q/street.jpg" -resize 290 work/stretch.jpg
ls -lh $q/*.jpg
