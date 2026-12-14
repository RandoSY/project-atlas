#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
exe=$(mktemp)
trap 'rm -f "$exe"' EXIT
cc -std=c99 -Wall -Wextra -Werror -pedantic -fsanitize=undefined -I src tests/test.c src/motion.c -o "$exe"
"$exe"
