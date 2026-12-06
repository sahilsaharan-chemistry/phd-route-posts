#!/bin/sh
# Installs Kokoro TTS (ONNX) and downloads the voice model files into templates/models/ (not committed: too big for git).
set -e
cd "$(dirname "$0")"
python3 -c "import kokoro_onnx" 2>/dev/null || pip install --break-system-packages -q kokoro-onnx soundfile
mkdir -p models
for f in kokoro-v1.0.onnx voices-v1.0.bin; do
  [ -s "models/$f" ] || curl -fsSL -o "models/$f" "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/$f"
done
python3 -c "from kokoro_onnx import Kokoro; Kokoro('models/kokoro-v1.0.onnx','models/voices-v1.0.bin'); print('kokoro ready')"
