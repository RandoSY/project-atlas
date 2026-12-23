#!/bin/sh
set -eu
base=$(dirname "$0")
exec "$base/.venv/bin/python" "$base/ias.py" "$@"
