#!/usr/bin/env bash
# Run from anywhere inside a checkout using bash path/to/run.sh.
set -euo pipefail
cd "$(dirname "$0")/../.."
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
include=walkthrough/desktop
for sketch in 0*/*/*.ino; do
  g++ -std=c++11 -I"$include" -x c++ -fsyntax-only "$sketch"
  echo "Syntax OK  $sketch"
done
for version in 10_StepLab/StepLab 10_StepLab/Run1/StepLab; do
  echo "Simulating $version"
  g++ -std=c++11 -I"$include" -DMOCK_FLASH -I"$version" "$include/exercise.cpp" -o "$tmp/session"
  "$tmp/session"
done
g++ -std=c++11 -x c++ 10_StepLab/HostTest/test.cpp.txt -o "$tmp/walk"
"$tmp/walk"
g++ -std=c++11 walkthrough/check.cpp -o "$tmp/check"
"$tmp/check"
echo "All desktop checks passed."
