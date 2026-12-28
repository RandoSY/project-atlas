set -eu
gcc -I. -I../tinyuf2/src test.c obj/fat.c -o obj/test
obj/test
