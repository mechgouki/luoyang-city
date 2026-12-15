set -e
magick "$REPO/_site/light-r356/master.jpg" -write mpr:base +delete mpr:base -crop 900x630+9660+3330 +repage -quality 94 -write work/07-hi.jpg +delete mpr:base -crop 1450x1015+6900+5050 +repage -quality 94 -write work/08-hi.jpg +delete mpr:base -crop 1900x1330+6650+6670 +repage -quality 94 -write work/09-hi.jpg +delete null:
for i in 07 08 09; do magick work/$i-hi.jpg -resize 510x357 -strip -quality 59 work/$i-lo.jpg; done
cp "$REPO/_site/light-r356/mobile.jpg" work/map-hi.jpg
magick work/map-hi.jpg -resize 735x -strip -quality 51 work/map-lo.jpg
ls -lh work/*-lo.jpg
