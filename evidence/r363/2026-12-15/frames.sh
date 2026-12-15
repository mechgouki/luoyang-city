set -euo pipefail
dir="$REPO"/research/places-r363/plates
mkdir -p "$dir"
function study_frames() {
 local suf=$1 img=$2
 local -a ar=()
 while read -r n x y w h; do
  ar+=(mpr:base -crop "${w}x${h}+${x}+${y}" +repage -write "work/$n-$suf.png" -quality 82 -write "$dir/$n-$suf.webp" +delete)
 done < art/areas.tsv
 magick "$img" -write mpr:base +delete "${ar[@]}" null:
}
study_frames old "$REPO"/_site/light-r356/master.jpg
study_frames new work/city.jpg
magick montage work/10*-new.png -tile 2x2 -geometry '+1+1' -quality 95 qa/newhomes.jpg
magick montage work/1?-new.png -tile 2x3 -geometry '720x480+2+2' -quality 94 qa/new6.jpg
du -sb "$dir"
