# Remotion V4 Production

CPU fallback for Debian 13 x86_64 with Node 24, uv, Python 3.12, Chromium with SwiftShader, Blender 4.3 and FFmpeg 7 with libass. Run `bash install.sh` and then `bash render.sh` from /workspace/codex. No server is required. For manual commands run `source env.sh` first.

The demo repeats a five-second Remotion scene six times with Vietnamese eSpeak NG audio and captions timed from individual synthesis buffers. It uses a Cycles still, React Three Fiber, Lottie and a fade. The SHA-256 key covers the scene, Blender script, environment script, render script and npm lock. Clear the local cache after system tool changes. The warm path verifies clip integrity and rebuilds audio, captions and final encoding. Compare consecutive runs with `time bash render.sh`. Expect 900 frames at 30 fps with AAC.

## Recovery

Place all 11 original parts together outside Git. Run `.venv/bin/python recover.py /path/to/parts` to verify each SHA-256 and stage extraction into a new directory. Inspect that tree and follow the original recovery guide for activation. Extraction and activation remain untested. VieNeu and Faster-Whisper packages require separate model weights. The fallback does not validate Hải Đăng or Whisper. HF offline mode and telemetry preferences do not enforce network isolation.
