#!/usr/bin/env bash
# gitfacts.sh — thin wrapper over gitfacts.py (read-only Git facts). See `gitfacts.sh --help`.
# No python3 → SKIP line, exit 0 (platform-optional).
here=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
py=$(command -v python3 || command -v python) || { echo "SKIP gitfacts: python3 not found"; exit 0; }
exec "$py" "$here/gitfacts.py" "$@"
