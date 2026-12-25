#!/usr/bin/env bash
# Final mix: VO (compressed, on top) + SFX (compressed so small sounds read, lightly ducked) + music (ducked under the VO).
# usage: tools/remix_music.sh clean.mp4 out.mp4 <duration> [sfx_gain=1.0] [music_gain=0.55]
set -e
IN=$1; OUT=$2; DUR=$3; SG=${4:-1.0}; MG=${5:-0.55}
ffmpeg -y -v error -i "$IN" -i assets/voiceover.mp3 -i assets/sfx.wav -i assets/music.wav -filter_complex \
 "[1:a]aresample=48000,acompressor=threshold=-24dB:ratio=3:attack=5:release=120:makeup=4dB,volume=1.4,asplit=3[vo][vsc1][vsc2];\
[2:a]aresample=48000,acompressor=threshold=-30dB:ratio=4:attack=2:release=80:makeup=8dB,volume=$SG[sx];\
[sx][vsc1]sidechaincompress=threshold=0.05:ratio=3:attack=10:release=200[sxd];\
[3:a]aresample=48000,volume=$MG[mu];[mu][vsc2]sidechaincompress=threshold=0.03:ratio=5:attack=20:release=350[mud];\
[vo][sxd][mud]amix=inputs=3:normalize=0:duration=longest,apad,atrim=0:$DUR,loudnorm=I=-13:TP=-2.0:LRA=9,aresample=192000,volume=2dB,alimiter=limit=0.75:level=0:attack=2:release=60,aresample=48000[a]" \
 -map 0:v -map "[a]" -c:v copy -c:a aac -b:a 192k -movflags +faststart "$OUT"
