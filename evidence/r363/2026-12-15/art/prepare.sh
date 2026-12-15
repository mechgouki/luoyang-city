set -euo pipefail
export MAGICK_THREAD_LIMIT=4
mkdir -p work
magick art/homes.png -crop 2x2@ +repage -resize 720x480! -depth 8 +adjoin work/tile-%d.rgb
i=0
for suffix in a b c d; do mv work/tile-$i.rgb work/10$suffix.rgb; i=$((i+1)); done
i=11
for k in market pond sand bend hill farm; do
 size=$(awk -v n="$i" '$1==n{print $4"x"$5}' art/areas.tsv)
 magick art/$k.png -resize "$size!" -depth 8 work/$i.rgb
 i=$((i+1))
done
