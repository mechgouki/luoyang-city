set -euo pipefail
for size in web large; do
 if [ "$size" = web ]; then W=548; Q=64; CW=1100; else W=1440; Q=93; CW=3350; fi
 dir=work/book-$size; mkdir -p "$dir"
 magick -define jpeg:size=3840x2160 work/city.jpg -resize "$CW"x -quality "$Q" "$dir"/cover.jpg
 for f in work/1*-*.png; do
   magick "$f" -resize "${W}x>" -sampling-factor 4:2:0 -strip -quality "$Q" "$dir/$(basename "$f" .png).jpg"
 done
 du -sb "$dir"
done
