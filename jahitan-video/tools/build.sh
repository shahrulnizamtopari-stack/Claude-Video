#!/bin/sh
# usage: NODE_MODULES=<dir holding three + esbuild> tools/build.sh
cd "$(dirname "$0")/.." && NODE_PATH="$NODE_MODULES" "$NODE_MODULES/.bin/esbuild" src/main.js --bundle --minify --format=iife --outfile=assets/world.bundle.js
