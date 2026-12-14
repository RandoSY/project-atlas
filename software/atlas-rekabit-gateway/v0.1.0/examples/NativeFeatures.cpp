#include <Arduino.h>
#include <AtlasRekaBit.h>
using namespace atlas;
MicroBitV2 micro; bool motion;
void setup(){Serial.begin(115200);micro.begin();micro.displayBegin();motion=micro.beginMotion();micro.microphoneEnable(true);}
void loop(){micro.serviceDisplay();micro.serviceSpeaker();micro.setPixel(0,0,micro.buttonA());micro.setPixel(4,4,micro.buttonB());static uint32_t last=0;if(millis()-last>=1000){last=millis();Serial.print("MIC raw: ");Serial.println(micro.microphoneRaw());MicroBitV2::XYZ a;if(motion&&micro.acceleration(a)){Serial.print(a.x);Serial.print(',');Serial.print(a.y);Serial.print(',');Serial.println(a.z);}}}
