set -euo pipefail
cd "$(dirname "$0")"
source env.sh
for bin in node uv ffmpeg ffprobe chromium blender; do command -v "$bin"; done
npm ci --prefer-offline --no-audit --no-fund
if [ ! -x .venv/bin/python ]; then uv venv --python 3.12 .venv; fi
uv pip sync requirements.txt
uv pip check
.venv/bin/python -c 'import faster_whisper,vieneu,espeakng_loader'
