#!/usr/bin/env bash
set -euo pipefail
mkdir -p vendor/sherpa-web
archive=$(mktemp)
trap 'rm -f "$archive"' EXIT
curl --fail --location --retry 3 https://pub.dev/api/archives/sherpa_onnx_web-2.0.4.tar.gz -o "$archive"
echo '428dfe500214efcdbac22cb449f1e77f52bd0907bedecba91fc2cb1a7a4196c5  '"$archive" | sha256sum -c -
tar -xzf "$archive" -C vendor/sherpa-web
ls -lh vendor/sherpa-web/assets
test -s vendor/sherpa-web/assets/sherpa-onnx-wasm-web.js
test -s vendor/sherpa-web/assets/sherpa-onnx-wasm-web.wasm
test -s vendor/sherpa-web/assets/sherpa-onnx-asr.js
