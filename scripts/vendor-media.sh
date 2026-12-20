#!/usr/bin/env bash
set -euo pipefail
npm install --prefix .echo-build --no-save --ignore-scripts --no-package-lock @ffmpeg/ffmpeg@0.12.15 @ffmpeg/core@0.12.10
mkdir -p vendor/ffmpeg vendor/core
cp -R .echo-build/node_modules/@ffmpeg/ffmpeg/dist/esm/. vendor/ffmpeg/
cp .echo-build/node_modules/@ffmpeg/core/dist/esm/ffmpeg-core.{js,wasm} vendor/core/
for pkg in ffmpeg core; do
  for f in LICENSE LICENSE.md README.md; do
    if test -f ".echo-build/node_modules/@ffmpeg/$pkg/$f"; then cp ".echo-build/node_modules/@ffmpeg/$pkg/$f" "vendor/$pkg/$f"; fi
  done
done
