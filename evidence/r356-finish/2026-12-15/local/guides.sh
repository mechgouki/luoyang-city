set -eu
mkdir -p guide thumbs
magick -limit thread 3 -limit memory 2400MiB original/master.jpg \
 \( +clone -crop 1584x1188+6950+2580 +repage -quality 96 -write guide/palace.jpg +delete \) \
 \( +clone -crop 1188x1188+6690+3610 +repage -quality 96 -write guide/temple.jpg +delete \) \
 \( +clone -crop 1680x1120+3500+4510 +repage -quality 95 -write guide/market.jpg +delete \) \
 \( +clone -crop 1776x1184+6712+6690 +repage -quality 96 -write guide/river.jpg +delete \) \
 \( +clone -crop 1800x1200+9080+3110 +repage -quality 96 -write guide/house.jpg +delete \) \
 \( +clone -crop 2048x960+6630+5100 +repage -quality 96 -write guide/gate.jpg +delete \) \
 \( +clone -crop 2200x1100+550+5430 +repage -quality 96 -write guide/water.jpg +delete \) \
 \( +clone -crop 2700x1200+10450+7400 +repage -quality 96 -write guide/farm.jpg +delete \) \
 \( +clone -crop 2900x1250+4370+1160 +repage -quality 96 -write guide/garden.jpg +delete \) \
 -resize 1672x941! -quality 96 guide/city.jpg
for f in guide/*.jpg; do magick "$f" -resize 490x thumbs/$(basename "$f");done
magick original/master.jpg -limit memory 3GiB -crop 6360x1230+4510+0 +repage -resize 2110x480\! -quality 95 guide/hills.jpg
