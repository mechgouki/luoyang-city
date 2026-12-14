set -eu
mkdir -p render
(
echo '<svg xmlns="http://www.w3.org/2000/svg" xmlns:inkscape="http://www.inkscape.org/namespaces/inkscape" width="332" height="350" viewBox="6890 4040 332 350">'
gzip -dc original/drawing.svgz|grep 'data-kind="tower"'
echo '</g></svg>') >render/tower.svg
inkscape render/tower.svg --export-filename=render/tower.png -w 1328 >/dev/null
magick render/tower.png -resize 332x350\! -depth 8 rgba:render/tower.rgba
for n in assets/*.png;do magick "$n" -depth 8 rgb:render/$(basename "$n" .png).rgb;done
