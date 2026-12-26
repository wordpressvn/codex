#!/usr/bin/env bash
set -euo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
command -v python3 >/dev/null || { echo 'Host Python 3.8+ is required for bootstrap.' >&2; exit 2; }
if [[ $# -eq 0 ]]; then set -- install; fi
exec python3 "$HERE/installer.py" "$@"
