#pragma once
#include <stdint.h>
#include <iostream>
#include <cassert>
static uint32_t clockMs=0;
uint32_t millis(){return clockMs;}
void delay(unsigned long ms){clockMs+=ms;}
struct Port{
 int ch=0;
 void begin(int){}
 int available(){return ch;}
 int read(){int c=ch;ch=0;return c;}
 template<class T> void print(T a){std::cout<<a;}
 template<class T> void println(T a){std::cout<<a<<"\n";}
} Serial;
