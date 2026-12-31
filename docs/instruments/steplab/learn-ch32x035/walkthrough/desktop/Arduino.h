#pragma once
#include <stdint.h>
#include <cassert>
#include <iostream>
#include <string>
using byte=uint8_t;
enum {LOW,HIGH,D1,D2,D3,D4,D5,D7,A0,OUTPUT,INPUT_PULLUP};
int key=HIGH,rawPot=2243,z=256;
uint32_t t;
uint32_t millis(){return t;}
void delay(int n){t+=n;}
void pinMode(int,int){}
void analogReadResolution(int){}
int analogRead(int){return rawPot;}
int digitalRead(int){return key;}
void digitalWrite(int,int){}
struct {void begin(int){} void println(){std::cout<<"\n";}template<class T> void print(T x){std::cout<<x;}template<class T> void println(T x){std::cout<<x<<"\n";} operator bool(){return true;}std::string input;int available(){return input.size();}char read(){char c=input[0];input.erase(0,1);return c;}} Serial;
