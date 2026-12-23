#!/bin/bash
# ./finish.sh video1.js "../videos/video 1"  -> the finished video in full size, captions and chapter times, in "<folder>/final"
set -e; cd "$(dirname "$0")"; ep=$1; dir=$2; mkdir -p "$dir/final"; export PRESET=${PRESET:-medium} CRF=${CRF:-19}
./render.sh "$ep" "$dir/final/video.mp4" "$dir/voices"; VOICE=$(realpath "$dir/voices") node captions.js "$ep" "$dir/final"
ffprobe -v error -show_entries format=duration,size,bit_rate -of default=nw=1 "$dir/final/video.mp4"
