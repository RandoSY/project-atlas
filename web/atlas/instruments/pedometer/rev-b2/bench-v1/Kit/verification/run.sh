#!/bin/sh
set -eu
cd "$(dirname "$0")"
bin=$(mktemp)
trap 'rm -f "$bin"' EXIT
g++ -std=c++11 -I. test.cpp -o "$bin"
for n in 0 1 2 3 4 5 6 7 8 9 10; do
 echo "Scenario $n"
 "$bin" "$n"
done
