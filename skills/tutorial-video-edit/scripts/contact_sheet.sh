#!/bin/zsh
# Contact sheet of a recording: one tile every <step> seconds from <start> to <end>, 4 columns, in time order.
# Use it to look at a long screen recording quickly: which states it passes through, and where anything private shows.
# Tiles read left to right, top to bottom; tile n is at <start> + n * <step>.
# usage: contact_sheet.sh <video> <start> <end> <step> <out.jpg>
set -e
video=$1; a=$2; b=$3; s=$4; out=$5
d=$(mktemp -d)
i=0; t=$a
while (( t <= b )); do
  ffmpeg -v error -y -ss $t -i "$video" -frames:v 1 -vf scale=640:-1 $d/$(printf %03d $i).jpg
  i=$((i+1)); t=$((t+s))
done
rows=$(( (i+3)/4 ))
ffmpeg -v error -y -framerate 1 -i $d/%03d.jpg -vf "tile=4x${rows}:padding=6:color=red" -frames:v 1 "$out"
echo "$out: $i tiles from $a, every ${s}s"
rm -r $d
