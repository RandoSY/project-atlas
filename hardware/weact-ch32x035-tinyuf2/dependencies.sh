#!/usr/bin/env bash
set -euo pipefail
fetch_source(){
  local dest="../${1##*/}"
  if test -e "$dest"; then echo "Already exists, check revision before using $dest"; return 1; fi
  mkdir "$dest"
  curl -fsSL "https://codeload.github.com/$1/tar.gz/$2" | tar xz --strip-components=1 -C "$dest"
}
fetch_source adafruit/tinyuf2 f3de5bf178fde76732909d9031b089962b60a613
fetch_source hathach/tinyusb 51f9280d2c50145689650d2fd9ffd213a1c0d8c2
fetch_source openwch/ch32x035 af1c85f9dada11d71ceaa8866b8874399567e97e
