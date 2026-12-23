#!/bin/sh
# usage: NODE_MODULES=<dir holding three + esbuild> tools/build.sh
cd "$(dirname "$0")/.." && export NODE_PATH="$NODE_MODULES"
"$NODE_MODULES/.bin/esbuild" src/main.js --bundle --minify --format=iife --outfile=assets/world.bundle.js
"$NODE_MODULES/.bin/esbuild" src/char_main.js --bundle --minify --format=iife --outfile=assets/char.bundle.js
"$NODE_MODULES/.bin/esbuild" src/full.js --bundle --minify --format=iife --outfile=assets/full.bundle.js
