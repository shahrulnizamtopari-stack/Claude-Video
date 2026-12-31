#!/bin/bash
# tools/mix.sh -> assets/mix.wav : voiceover on top, music ducked under it, effects; about -14 LUFS
cd "$(dirname "$0")/.."; D=$(grep -oP "DUR: \K[\d.]+" assets/story.js)
ffmpeg -v error -y -i assets/voiceover.wav -i assets/music.wav -i assets/sfx.wav -filter_complex "
[0:a]aresample=48000,aformat=channel_layouts=mono,highpass=f=80,apad=whole_dur=$D,asplit[v][k];
[1:a]volume=0.26[m0];[m0][k]sidechaincompress=threshold=0.03:ratio=5:attack=15:release=260[m];
[2:a]volume=0.30[s];
[v][m][s]amix=inputs=3:normalize=0,loudnorm=I=-14:TP=-1.2:LRA=7,volume=1dB,aresample=48000,aformat=channel_layouts=stereo,atrim=0:$D[o]" -map "[o]" assets/mix.wav
ffmpeg -hide_banner -nostats -i assets/mix.wav -af ebur128=peak=true:framelog=quiet -f null - 2>&1 | grep -E "I:|Peak:"
