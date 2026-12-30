#!/bin/bash
# plate (JPEG) + text (transparent PNG) + mix.wav -> renders/stadium-bukit-jalil.mp4 ; "clean" also keeps the plate without text
set -e; cd "$(dirname "$0")/../renders"; C="scale=in_range=full:out_range=tv:in_color_matrix=bt601:out_color_matrix=bt709:flags=lanczos,format=yuv420p,setparams=range=tv:colorspace=bt709:color_primaries=bt709:color_trc=bt709"
X="-c:v libx264 -preset slow -profile:v high -color_range tv -colorspace bt709 -color_primaries bt709 -color_trc bt709 -movflags +faststart"
[ "$1" = clean ] && ffmpeg -v error -y -framerate 30 -i plate/%05d.jpg -vf "$C" $X -crf 17 -maxrate 22M -bufsize 30M clean-plate.mp4
ffmpeg -v error -y -framerate 30 -i plate/%05d.jpg -framerate 30 -i text/%05d.png -i mix.wav -filter_complex "[0]scale=in_range=full:out_range=full:in_color_matrix=bt601,format=gbrp[a];[1]format=gbrap[b];[a][b]overlay=format=gbrp,scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p,setparams=range=tv:colorspace=bt709:color_primaries=bt709:color_trc=bt709[v]" -map "[v]" -map 2:a $X -crf 17 -maxrate 22M -bufsize 30M -c:a aac -b:a 256k -shortest stadium-bukit-jalil.mp4
ffprobe -v error -show_entries stream=codec_name,width,height,nb_frames,pix_fmt,color_range,duration -of compact stadium-bukit-jalil.mp4; ls -la stadium-bukit-jalil.mp4
# smaller copy for phone and TikTok
ffmpeg -v error -y -i stadium-bukit-jalil.mp4 -c:v libx264 -preset medium -crf 21 -maxrate 9M -bufsize 16M -profile:v high -color_range tv -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a copy -movflags +faststart upload.tmp.mp4 && mv upload.tmp.mp4 stadium-bukit-jalil-upload.mp4
