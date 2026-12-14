# XC8 compiler path can be overridden: make XC8=/path/to/xc8-cc
XC8 ?= xc8-cc
.PHONY: all clean
all:
	$(XC8) -mcpu=16F1827 -O1 -I../src -o bench.hex main.c ../src/motion.c
clean:
	rm -f bench.hex bench.elf bench.map bench.sym bench.lst
