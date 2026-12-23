#!/usr/bin/env bash
# Final mix onto a rendered film, without re-rendering the picture. VO is optional (demo reel has none).
# usage: tools/mix.sh in.mp4 out.mp4 <seconds> [sfx_gain=1.0] [music_gain=0.6]
set -e; cd "$(dirname "$0")/.."
IN=$1; OUT=$2; DUR=$3; SG=${4:-1.0}; MG=${5:-0.6}; END="apad,atrim=0:$DUR"
if [ -f assets/voiceover.mp3 ]; then
 ffmpeg -y -v error -i "$IN" -i assets/voiceover.mp3 -i assets/sfx.wav -i assets/music.wav -filter_complex \
 "[1:a]aresample=48000,aformat=channel_layouts=stereo,acompressor=threshold=-24dB:ratio=3:attack=5:release=120:makeup=4dB,apad=whole_dur=$DUR,asplit=3[vo][k1][k2];\
[2:a]volume=$SG[s0];[s0][k1]sidechaincompress=threshold=0.05:ratio=2:attack=30:release=200[s];\
[3:a]volume=$MG[m0];[m0][k2]sidechaincompress=threshold=0.03:ratio=5:attack=20:release=350[m];\
[vo][s][m]amix=inputs=3:normalize=0:duration=longest,$END,loudnorm=I=-13:TP=-1:LRA=9,aresample=48000[a]" \
 -map 0:v -map "[a]" -c:v copy -c:a aac -b:a 192k -movflags +faststart "$OUT"
else
 ffmpeg -y -v error -i "$IN" -i assets/sfx.wav -i assets/music.wav -filter_complex \
 "[1:a]volume=$SG[s];[2:a]volume=$MG[m];[s][m]amix=inputs=2:normalize=0:duration=longest,$END,loudnorm=I=-16:TP=-1:LRA=12,aresample=48000[a]" \
 -map 0:v -map "[a]" -c:v copy -c:a aac -b:a 192k -movflags +faststart "$OUT"
fi
