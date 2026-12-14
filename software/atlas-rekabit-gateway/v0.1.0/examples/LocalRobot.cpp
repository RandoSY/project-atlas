// Replace src/main.cpp with this example for a local motor test.
// Wheels off the floor. Hold A to run, release to stop. No BLE.
#include <Arduino.h>
#include <AtlasRekaBit.h>
using namespace atlas;
RekaBit reka; MicroBitV2 micro; bool ok=false;
void setup(){micro.begin();ok=reka.begin();}
void loop(){reka.servicePower();bool p=false,l=false,o=false;
 if(ok&&micro.buttonA()&&reka.isPowerOn(p)&&p&&reka.isLowBatt(l)&&!l&&reka.isOvervoltage(o)&&!o){if(!reka.runMotor(MotorChannel::M1,MotorDirection::Forward,50))ok=false;}
 else reka.brakeMotor(MotorChannel::All);
 delay(30);
}
