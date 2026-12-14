#!/usr/bin/env bash
# Setup for Berlin in 30 video engine (idempotent)
set -e
cd "$(dirname "$0")"
pip install --break-system-packages -q kokoro-onnx soundfile scipy pillow numpy librosa 2>&1 | grep -v -i "warning" || true
mkdir -p models cache
REL=https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0
[ -s models/kokoro-v1.0.onnx ] || curl -sL -m 600 -o models/kokoro-v1.0.onnx $REL/kokoro-v1.0.onnx
[ -s models/voices-v1.0.bin ]  || curl -sL -m 300 -o models/voices-v1.0.bin  $REL/voices-v1.0.bin
which ffmpeg >/dev/null || (apt-get update -q && apt-get install -y -q ffmpeg)
python3 -c "import kokoro_onnx, soundfile, scipy, PIL, numpy; print('setup ok')"
ls -la models
