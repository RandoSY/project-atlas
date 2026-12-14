// Replace src/main.cpp with this sketch. 0-3.3V non-body-connected sensor only.
#include <Arduino.h>
#include <AtlasRekaBit.h>
using namespace atlas;
MicroBitV2 micro;
void setup(){Serial.begin(115200);micro.begin();Serial.println("ms,p0,p1,p2");}
void loop(){Serial.print(millis());Serial.print(',');Serial.print(micro.analogEdge(0));Serial.print(',');Serial.print(micro.analogEdge(1));Serial.print(',');Serial.println(micro.analogEdge(2));delay(20);}
