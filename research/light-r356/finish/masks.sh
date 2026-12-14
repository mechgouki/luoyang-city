set -e
mkdir -p render
q=city/research/light-r356
export MAGICK_THREAD_LIMIT=2 MAGICK_MEMORY_LIMIT=3200MiB
magick original/master.jpg -depth 8 rgb:render/base.rgb &
for p in roads water houses lots trees groves guess buildings; do magick "$q/layers/$p.webp" -alpha extract -depth 8 gray:render/$p.mask;done
magick "$q/layers/houses.webp" -alpha extract -blur 0x10 -depth 8 gray:render/density.mask
magick "$q/layers/groves.webp" -alpha extract -blur 0x7 -depth 8 gray:render/leaf.mask
magick "$q/layers/water.webp" -alpha extract -blur 0x5 -depth 8 gray:render/shore.mask
magick "$q/layers/water.webp" -alpha extract -blur 0x27 -depth 8 gray:render/bank.mask
magick "$q/layers/roads.webp" -alpha extract -blur 0x2 -depth 8 gray:render/path.mask
magick "$q/layers/lots.webp" -alpha extract -blur 0x5 -depth 8 gray:render/yards.mask
wait
