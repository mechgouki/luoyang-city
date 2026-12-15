set -e
mkdir -p work
(
echo '<svg xmlns="http://www.w3.org/2000/svg" xmlns:inkscape="http://www.inkscape.org/namespaces/inkscape" width="332" height="350" viewBox="6890 4040 332 350">'
gzip -dc input/old.svgz | grep 'data-kind="tower"'
echo '</g></svg>') >work/tower.svg
inkscape work/tower.svg --export-filename=work/tower.png -w 2656 >/dev/null
magick work/tower.png -depth 8 RGBA:work/tower.raw
magick work/tower.png -gravity east -crop 700x2800+110+0 +repage -resize x790 -background '#b09774' -alpha remove work/tw.jpg
for n in art/*.png input/core.jpg input/link.jpg;do
 s=$(basename "${n%.*}"); if [ "$n" = input/link.jpg ];then s=priorlink;fi
 magick "$n" -depth 8 RGB:work/$s.rgb
 magick "$n" -resize '780x640>' -quality 91 work/m-$s.jpg
done
