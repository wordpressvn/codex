set -euo pipefail
cd "$(dirname "$0")"
source env.sh
mkdir -p public cache
key=$(sha256sum art.py scene.jsx package-lock.json render.sh env.sh | sha256sum | cut -d' ' -f1)
clip=cache/$key.mp4
if [[ ! -s $clip ]] || ! sha256sum -c "$clip.sha"; then
 echo MISS "$key"
 blender -b -t 3 --python-exit-code 1 -P art.py
 node_modules/.bin/remotion render scene.jsx Orbit "cache/$key.tmp.mp4" --browser-executable=/usr/bin/chromium --gl=swiftshader --concurrency=2 --overwrite
 mv "cache/$key.tmp.mp4" "$clip"
 sha256sum "$clip" > "$clip.sha"
else
 echo HIT "$key"
fi
.venv/bin/python speech.py
ffmpeg -v error -y -stream_loop 5 -i "$clip" -i voice.wav -vf ass=words.ass -c:v libx264 -threads 3 -preset veryfast -crf 17 -pix_fmt yuv420p -af apad -c:a aac -t 30 demo.mp4
ffprobe -v error -show_entries stream=codec_name,width,height,nb_frames,duration,r_frame_rate demo.mp4
