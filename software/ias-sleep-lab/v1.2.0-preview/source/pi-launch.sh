#!/bin/sh
# The remainder of this file is a gzip archive. Unpack into a private,
# randomly named directory. The user's database stays outside it.
set -eu
umask 077
export IAS_PI_LAUNCHER="$(readlink -f "$0")"
work=$(mktemp -d "${TMPDIR:-/tmp}/ias.XXXXXXXX")
child=''
cleanup() {
    if [ -n "$child" ]; then kill "$child" 2>/dev/null || true; fi
    rm -rf -- "$work"
}
trap cleanup EXIT
trap 'exit 143' TERM HUP INT
tail -n +@LINE@ "$IAS_PI_LAUNCHER" | tar -xzf - -C "$work"
# Explicit stdin is essential. Shell background jobs otherwise receive EOF,
# which would immediately close an MCP session.
export PYTHONHOME="$work/usr" PYTHONPATH="$work/modules"
exec 3<&0
"$work/usr/bin/python3.11" -B -s -S "$work/app/main.py" "$@" <&3 3<&- &
child=$!
status=0
wait "$child" || status=$?
child=''
exit "$status"
