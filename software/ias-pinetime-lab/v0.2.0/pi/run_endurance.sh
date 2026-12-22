#!/usr/bin/env bash
set -eu
cd "$(dirname "$0")"
case "${2:-180}" in
  180|1800|86400|259200) seconds="${2:-180}";;
  *) echo 'Use 180, 1800, 86400 or 259200 seconds.' >&2; exit 2;;
esac
if [ -z "${1:-}" ]; then echo 'Usage: bash run_endurance.sh AA:BB:CC:DD:EE:FF [seconds]' >&2; exit 2; fi
umask 077
mkdir -p data
base=data/ias-lab-$(date -u +%Y%m%dT%H%M%SZ)-$$
echo "Writing $base.json and $base.sqlite3"
df -h .
free -h
exec .venv/bin/python ias_pinetime.py collect --emulator "$1" --db "$base.sqlite3" --duration "$seconds" --read-seconds 60 --retry-seconds 2 --status-seconds 10 --report "$base.json"
