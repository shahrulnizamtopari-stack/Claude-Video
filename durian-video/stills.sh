#!/usr/bin/env bash
# stills.sh <outdir> <pct> <spp> shot:frames ...   runs two shots at a time
cd "$(dirname "$0")"; export BLENDER_USER_RESOURCES=$PWD/assets/buser; o=$1; p=$2; s=$3; shift 3
printf '%s\n' "$@" | xargs -P 2 -I{} sh -c 'x={}; venv/bin/python film.py ${x%%:*} --frames ${x#*:} --pct '$p' --spp '$s' --out '$o' 2>&1 | grep -E "FRAME|rror|line [0-9]+, in"'
