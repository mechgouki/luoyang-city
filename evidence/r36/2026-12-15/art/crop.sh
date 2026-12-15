set -e
mkdir -p work input
function plate_crop(){
 local x=$(($2-6830)) y=$(($3-2440))
 magick work/draft.jpg -crop "$(($4*2))x$(($5*2))+$((x*2))+$((y*2))" +repage -resize 1920x1920\> -quality 96 input/$1.jpg
 magick input/$1.jpg -resize 545 work/$1.jpg
}
plate_crop court 7290 2560 1190 850
plate_crop hall 7410 2750 640 480
plate_crop gate 7400 3290 570 380
plate_crop south 7250 3210 1230 540
plate_crop temple 6850 3970 590 590
plate_crop road 6830 3650 1650 990
plate_crop west 6830 2440 650 1220
plate_crop eastern 7720 3650 760 990
magick input/old.jpg -crop 756x2570+7260+4510 +repage -quality 97 input/link.jpg
magick input/link.jpg -resize x630 work/link.jpg

