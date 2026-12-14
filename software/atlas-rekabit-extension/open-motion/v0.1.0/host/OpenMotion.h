#pragma once
#include <Arduino.h>
#include <Wire.h>
/* Optional Arduino/PlatformIO helper. Use only with the ATLAS extension
 * identity, never send extension writes to a stock PIC. All calls report bus
 * failure; caller must stop issuing motion commands after an error. */
class OpenMotion {
  TwoWire &bus;
  bool identified=false;
  bool readReg(uint8_t r,uint8_t *p,uint8_t n) {
    bus.beginTransmission(8); bus.write(r);
    if(bus.endTransmission(false)!=0)return false;
    if(bus.requestFrom((uint8_t)8,n)!=n)return false;
    for(uint8_t i=0;i<n;i++) {if(!bus.available())return false;p[i]=bus.read();}
    return true;
  }
  bool wr(uint8_t r,uint8_t d) {
    if(!identified)return false;
    bus.beginTransmission(8);bus.write(r);bus.write(d);
    return bus.endTransmission()==0;
  }
  static int32_t signed32(const uint8_t*p){uint32_t u=(uint32_t)p[0]|((uint32_t)p[1]<<8)|((uint32_t)p[2]<<16)|((uint32_t)p[3]<<24);return u<=0x7fffffffUL?(int32_t)u:-1-(int32_t)(0xffffffffUL-u);}
  static int16_t signed16(const uint8_t*p){uint16_t u=(uint16_t)p[0]|((uint16_t)p[1]<<8);return u<=32767?(int16_t)u:(int16_t)(-1-(int32_t)(65535u-u));}
public:
  explicit OpenMotion(TwoWire &w=Wire):bus(w){}
  bool begin(){uint8_t revision=0,id=0;identified=readReg(0,&revision,1)&&readReg(0x10,&id,1)&&revision==0xA1&&id==0xA7;return identified;}
  bool fault(uint8_t &f){return identified&&readReg(0x29,&f,1);}
  bool clearFault(){return wr(0x29,0xC3);}
  bool enableEncoders(){return wr(0x12,5);}
  bool stop(){return wr(0x2B,0xE0);}
  bool heartbeat(){return wr(0x2A,0);}
  /* Staging writes are inert until commit. Do not continue after bus failure.
   * Stop request is best effort; target watchdog is the independent fallback. */
  bool target(int16_t left,int16_t right){uint16_t l=(uint16_t)left,r=(uint16_t)right;return wr(0x20,l&255)&&wr(0x21,l>>8)&&wr(0x22,r&255)&&wr(0x23,r>>8)&&wr(0x28,2)&&wr(0x2B,2);}
  bool snapshot(int32_t &l,int32_t &r,int16_t &lv,int16_t &rv){uint8_t b[12];if(!wr(0x2B,1)||!readReg(0x14,b,12))return false;l=signed32(b);r=signed32(b+4);lv=signed16(b+8);rv=signed16(b+10);return true;}
};
