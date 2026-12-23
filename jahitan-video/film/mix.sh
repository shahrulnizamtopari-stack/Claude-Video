#!/bin/bash
# mix.sh vo.wav bed.wav out.wav : bed ducks under the voice, then loudness to -14 LUFS
set -e
F="[0]aresample=48000,pan=stereo|c0=c0|c1=c0,apad=whole_dur=37.125,asplit[v][k];[1]volume=0.80[b];[b][k]sidechaincompress=threshold=0.03:ratio=3:attack=15:release=260[d];[v][d]amix=inputs=2:normalize=0"
ffmpeg -v error -y -i $1 -i $2 -filter_complex "$F,alimiter=limit=0.80:level=disabled[o]" -map "[o]" -t 37.125 /tmp/pm_a.wav 2>/dev/null
L=$(ffmpeg -hide_banner -nostats -i /tmp/pm_a.wav -af ebur128=framelog=quiet -f null - 2>&1 | awk '/ I:/{print $2}' | tail -1); G=$(python3 -c "print(round(-14-($L),2))")
ffmpeg -v error -y -i /tmp/pm_a.wav -af "volume=${G}dB,alimiter=limit=0.84:level=disabled:attack=2:release=60" -ar 48000 $3; rm /tmp/pm_a.wav
