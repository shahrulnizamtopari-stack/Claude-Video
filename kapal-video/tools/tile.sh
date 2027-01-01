#!/bin/bash
# tile.sh dir out.jpg cols : tile f_*.jpg by time
cd "$1"; L=($(ls f_*.jpg | sort -t_ -k2 -n)); echo "${L[@]}"; A=(); for f in "${L[@]}"; do A+=(-i $f); done
S=$(python3 -c "
n=${#L[@]};c=$3
print('|'.join(('+'.join(['w0']*(i%c)) or '0')+'_'+('+'.join(['h0']*(i//c)) or '0') for i in range(n)))")
ffmpeg -v error -y "${A[@]}" -filter_complex "xstack=inputs=${#L[@]}:layout=$S:fill=black,scale=2000:-1" "$2"
