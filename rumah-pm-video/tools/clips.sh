#!/bin/bash
# assets/clip/<name>.mp4 -> assets/clip/<name>/001.jpg ... (one jpeg per film frame; the frames are not in git)
cd "$(dirname "$0")/../assets/clip"; for v in *.mp4; do n=${v%.mp4}; mkdir -p $n; ffmpeg -v error -y -i $v -q:v 2 $n/%03d.jpg; echo $n $(ls $n | wc -l); done
