set -eu
mkdir -p work/layers
node off/separate.mjs
for t in earth lots roads buildings houses trees groves light tower guess water; do
 f="work/layers/$t"
 inkscape "$f.svg" -w 1650 -o "$f.png" 2>>work/layers/ink.log
 magick "$f.png" -alpha extract -format "$t %# %[fx:mean]\n" info:
done
