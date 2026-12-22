#!/bin/bash
# finish.sh workdir out.mp4 : fr/ + cap/ + o.wav -> graded preview (glow, vignette, grain, dive into dark red)
set -e; W=$1
ffmpeg -v error -y -framerate 24 -i $W/fr/%04d.png -framerate 24 -i $W/cap/%04d.png -i $W/o.wav -filter_complex "[0]format=gbrp,split[a][b];[b]curves=all='0/0 0.6/0 1/0.9',gblur=sigma=20[g];[a][g]blend=all_mode=screen:all_opacity=.5,format=yuv444p,eq=gamma=1.10:saturation=1.04,vignette=PI/8,fade=t=in:st=4.375:d=0.12:color=0xffe2d0:enable='between(t,4.37,4.5)',fade=t=out:st=6.62:d=0.34:color=0x2a0505,noise=alls=4:allf=t+u[v];[v][1]overlay=format=auto,format=yuv420p[o]" -map "[o]" -map 2 -c:v libx264 -crf 16 -preset slow -c:a aac -b:a 192k -t 7 -movflags +faststart $2
