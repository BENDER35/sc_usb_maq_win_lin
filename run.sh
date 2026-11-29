#!/usr/bin/env bash
# Lanzador para Linux y macOS.
set -euo pipefail
DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
if command -v python3 >/dev/null 2>&1; then
    exec python3 "$DIR/iso_tool.py" "$@"
fi
echo "Se necesita Python 3.8 o superior." >&2
exit 1
