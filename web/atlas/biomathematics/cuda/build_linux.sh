#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
nvcc -O3 -std=c++14 -arch=sm_52 biomath.cu -o biomath
