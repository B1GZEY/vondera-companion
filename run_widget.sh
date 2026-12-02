#!/usr/bin/env bash
set -euo pipefail

PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$PROJECT_DIR"

if [ ! -f "$PROJECT_DIR/dist/Vondera_Companion.html" ]; then
  python3 "$PROJECT_DIR/src/build_widget.py"
fi

exec python3 "$PROJECT_DIR/src/vondera_float.py" "$@"
