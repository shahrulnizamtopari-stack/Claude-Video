#!/bin/bash
# assemble.sh <ff: Pak Mat frames 720x1280> <wf: skin frames 1080x1920> <cf: caption frames> <audio.wav> <outdir>
# -> clean.mp4 (plate, no captions) and pak-mat-final.mp4 (captions composited, so text can change without rendering 3D)
set -e; FF=$1; WF=$2; CF=$3; AU=$4; O=$5; mkdir -p $O; X="-c:v libx264 -preset medium -crf 15 -pix_fmt yuv420p -color_primaries bt709 -color_trc bt709 -colorspace bt709"
G="scale=1080:1920:flags=lanczos,unsharp=5:5:0.55:5:5:0,format=gbrp,split[a][b];[b]curves=all='0/0 0.6/0 1/0.9',gblur=sigma=40[g];[a][g]blend=all_mode=screen:all_opacity=.5,scale=out_color_matrix=bt709:out_range=tv,format=yuv444p,eq=gamma=1.10:saturation=1.04,vignette=PI/8"
ffmpeg -v error -y -framerate 24 -start_number 0 -i $FF/%04d.png -frames:v 188 -filter_complex "[0]$G,fade=t=in:st=4.80:d=0.13:color=0xffe2d0:enable='between(t,4.82,4.95)',fade=t=out:st=7.42:d=0.38:color=0x2a0505,noise=alls=4:allf=t+u,format=yuv420p[o]" -map "[o]" $X $O/p1.mp4 &
[ -s $O/p2.mp4 ] || ffmpeg -v error -y -framerate 24 -start_number 188 -i $WF/f%04d.jpg -frames:v 595 -vf "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p" $X $O/p2.mp4 &
ffmpeg -v error -y -framerate 24 -start_number 783 -i $FF/%04d.png -frames:v 108 -filter_complex "[0]$G,noise=alls=4:allf=t+u,format=yuv420p[o]" -map "[o]" $X $O/p3.mp4 &
wait; printf "file p1.mp4\nfile p2.mp4\nfile p3.mp4\n" > $O/l.txt; ffmpeg -v error -y -f concat -safe 0 -i $O/l.txt -i $AU -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k $O/clean.mp4
ffmpeg -v error -y -i $O/clean.mp4 -framerate 24 -i $CF/%04d.png -filter_complex "[1]scale=out_color_matrix=bt709:out_range=tv,format=yuva444p[c];[0][c]overlay=format=auto,format=yuv420p[o]" -map "[o]" -map 0:a -c:v libx264 -preset medium -crf 19 -maxrate 8M -bufsize 16M -pix_fmt yuv420p -color_primaries bt709 -color_trc bt709 -colorspace bt709 -c:a copy -movflags +faststart $O/pak-mat-final.mp4
