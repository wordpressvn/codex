# Remotion V4 — execution contract

- Prefer running the existing deterministic CLI instead of rewriting pipeline or installing dependencies.
- First setup: materialize the 11 exact manifest files through authorized Library tools in one batch if supported or user transfer into parts/. No direct private Library URLs, no credentials, no package reinstall.
- Run `bash install.sh` once. If READY already exists, it runs preflight and skips successful installation and test. Do not run full benchmark again unless asked.
- Render: `bash install.sh render ABS_STORY --out ABS_NEW_OUTPUT`. Batch: `bash install.sh batch ABS_STORIES_DIR --out ABS_NEW_DIR`.
- Use existing openframe-story schema and templates. Read only relevant source files. Do not re-read giant logs or model weights. Summarize report.json and provide MP4, not frame-by-frame log.
- Do not bypass network isolation, sudo, install alternate versions or delete user caches to fix failure. Report exact missing file, ABI or permissions. No public upload, credentials, or commits of binary assets.
- Use cache and CPU. User requested minimal AI allowance; one command per job/batch, wait for exit, inspect concise final reports. No repeated cold render without reason. 
