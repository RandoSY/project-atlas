#pragma once
#include <Arduino.h>
#include <Wire.h>
#include <Adafruit_NeoPixel.h>
#include "RekaProtocol.h"
namespace atlas {
class RekaBit : public RekaProtocol {
 public:
 explicit RekaBit(TwoWire &wire=Wire):wire_(wire),pixels_(2,8,NEO_GRB+NEO_KHZ800){}
 bool begin(bool startWire=true){if(startWire)wire_.begin();wire_.setClock(100000);pixels_.begin();clearAllRgbPixels();powerKnown_=false;bool stopped=stopAll();bool on=false;bool read=isPowerOn(on);powerKnown_=read;lastPower_=on;return stopped&&read;}
 bool i2cRead(uint8_t reg,uint8_t &v) override;
 bool i2cWrite(uint8_t reg,uint8_t v) override;
 void clearAllRgbPixels(){setAllRgbPixelsColor(0);}
 void setRgbBrightness(int b){brightness_=uint8_t(limit(b,0,255));showPixels();}
 void setAllRgbPixelsColor(uint32_t c){color_[0]=color_[1]=c&0xffffff;showPixels();}
 bool setRgbPixelColor(int i,uint32_t c){if(i<0||i>1)return invalid();color_[i]=c&0xffffff;showPixels();return true;}
 // Call often; returns true when a sampled OFF->ON transition occurs.
 // Automatically sends stopAll on the transition; optional MakeCode-style reset.
 bool servicePower(bool resetOnRise=false);
 private:
 TwoWire &wire_;Adafruit_NeoPixel pixels_;uint32_t color_[2]={0,0};uint8_t brightness_=25;
 bool powerKnown_=false,lastPower_=false;uint32_t lastPoll_=0;
 void showPixels();
};
class MicroBitV2 {
 public:
 // n-able variant pin indices; not raw Nordic GPIO numbers.
 enum Pin : uint8_t { ButtonA=5,ButtonB=11,Logo=26,Speaker=27,MicEnable=28,MicIn=29 };
 struct XYZ { float x,y,z; };
 explicit MicroBitV2(TwoWire &internal=Wire1):internal_(internal){}
 void begin(){pinMode(ButtonA,INPUT_PULLUP);pinMode(ButtonB,INPUT_PULLUP);internal_.begin();internal_.setClock(100000);}
 bool buttonA(){return digitalRead(ButtonA)==LOW;}
 bool buttonB(){return digitalRead(ButtonB)==LOW;}
 int analogEdge(uint8_t pin){return pin<=2?analogRead(pin):-1;}
 void microphoneEnable(bool on){pinMode(MicEnable,OUTPUT);digitalWrite(MicEnable,on?HIGH:LOW);}
 int microphoneRaw(){return analogRead(MicIn);}
 uint16_t microphonePeakToPeak(uint32_t windowMs=20);
 // Resistive touch to ground, not capacitive MakeCode-equivalent touch.
 bool touchGround(uint8_t pin=Logo){if(pin!=Logo&&pin>2)return false;pinMode(pin,INPUT_PULLUP);return digitalRead(pin)==LOW;}
 void speakerTone(unsigned hz,unsigned ms);
 void speakerOff();
 void serviceSpeaker();
 void displayBegin();void displayEnd();void setPixel(uint8_t x,uint8_t y,bool on);void setRows(const uint8_t *rows);void clearDisplay();void serviceDisplay();
 bool beginMotion();bool acceleration(XYZ &g);bool magneticField(XYZ &uT);
 bool readInternal(uint8_t addr,uint8_t reg,uint8_t *dst,uint8_t n);
 bool writeInternal(uint8_t addr,uint8_t reg,uint8_t v);
 private:
 TwoWire &internal_;bool display_=false,accel_=false,mag_=false;uint8_t rows_[5]={0};uint8_t row_=0;uint32_t lastScan_=0;uint32_t speakerHalf_=0,speakerLast_=0,speakerStart_=0,speakerDuration_=0;bool speakerLevel_=false;
};
}
