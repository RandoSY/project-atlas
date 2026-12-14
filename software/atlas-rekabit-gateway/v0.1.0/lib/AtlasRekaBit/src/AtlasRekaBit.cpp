#include "AtlasRekaBit.h"
namespace atlas {
bool RekaBit::i2cRead(uint8_t reg,uint8_t &v){wire_.beginTransmission(address);wire_.write(reg);if(wire_.endTransmission(false)!=0){error_=Error::BusWrite;return false;}if(wire_.requestFrom(address,uint8_t(1))!=1||!wire_.available()){error_=Error::BusRead;return false;}v=uint8_t(wire_.read());error_=Error::None;return true;}
bool RekaBit::i2cWrite(uint8_t reg,uint8_t v){wire_.beginTransmission(address);wire_.write(reg);wire_.write(v);if(wire_.endTransmission()!=0){error_=Error::BusWrite;return false;}error_=Error::None;return true;}
void RekaBit::showPixels(){for(int i=0;i<2;i++){uint32_t c=color_[i];auto scale=[this](uint8_t x){return uint8_t(uint16_t(x)*brightness_/255);};pixels_.setPixelColor(i,scale(c>>16),scale(c>>8),scale(c));}pixels_.show();}
bool RekaBit::servicePower(bool resetOnRise){uint32_t now=millis();if(now-lastPoll_<200)return false;lastPoll_=now;bool p;if(!isPowerOn(p)){powerKnown_=false;stopAll();return false;}bool rise=(!powerKnown_||!lastPower_)&&p;bool fall=powerKnown_&&lastPower_&&!p;lastPower_=p;powerKnown_=true;if(fall||rise){stopAll();if(rise&&resetOnRise)NVIC_SystemReset();}return rise;}
uint16_t MicroBitV2::microphonePeakToPeak(uint32_t ms){if(ms>100)ms=100;int lo=32767,hi=0;uint32_t t=millis();do{int v=microphoneRaw();if(v<lo)lo=v;if(v>hi)hi=v;}while(millis()-t<ms);return uint16_t(hi-lo);}
void MicroBitV2::speakerTone(unsigned hz,unsigned ms){speakerOff();if(!hz||!ms)return;if(hz>2000)hz=2000;if(hz<20)hz=20;pinMode(Speaker,OUTPUT);speakerHalf_=500000UL/hz;speakerLast_=micros();speakerStart_=millis();speakerDuration_=ms;}
void MicroBitV2::speakerOff(){speakerHalf_=0;pinMode(Speaker,OUTPUT);digitalWrite(Speaker,LOW);speakerLevel_=false;}
void MicroBitV2::serviceSpeaker(){if(!speakerHalf_)return;if(millis()-speakerStart_>=speakerDuration_){speakerOff();return;}uint32_t t=micros();if(t-speakerLast_>=speakerHalf_){speakerLast_=t;speakerLevel_=!speakerLevel_;digitalWrite(Speaker,speakerLevel_?HIGH:LOW);}}
static const uint8_t rowPins[]={21,22,23,24,25};static const uint8_t colPins[]={4,7,3,6,10};
void MicroBitV2::displayBegin(){for(auto p:rowPins){digitalWrite(p,LOW);pinMode(p,OUTPUT);}for(auto p:colPins){digitalWrite(p,HIGH);pinMode(p,OUTPUT);}display_=true;}
void MicroBitV2::displayEnd(){display_=false;for(auto p:rowPins){digitalWrite(p,LOW);pinMode(p,INPUT);}for(auto p:colPins){digitalWrite(p,HIGH);pinMode(p,INPUT);}}
void MicroBitV2::setPixel(uint8_t x,uint8_t y,bool on){if(x>=5||y>=5)return;if(on)rows_[y]|=1u<<x;else rows_[y]&=~(1u<<x);}
void MicroBitV2::setRows(const uint8_t *r){for(int i=0;i<5;i++)rows_[i]=r[i]&31;}
void MicroBitV2::clearDisplay(){for(auto &r:rows_)r=0;}
void MicroBitV2::serviceDisplay(){if(!display_)return;uint32_t t=micros();if(t-lastScan_<1000)return;lastScan_=t;for(auto p:rowPins)digitalWrite(p,LOW);for(int x=0;x<5;x++)digitalWrite(colPins[x],(rows_[row_]&(1u<<x))?LOW:HIGH);digitalWrite(rowPins[row_],HIGH);row_=(row_+1)%5;}
bool MicroBitV2::readInternal(uint8_t a,uint8_t r,uint8_t *d,uint8_t n){internal_.beginTransmission(a);internal_.write(r);if(internal_.endTransmission(false)!=0)return false;if(internal_.requestFrom(a,n)!=n)return false;for(uint8_t i=0;i<n;i++){if(!internal_.available())return false;d[i]=internal_.read();}return true;}
bool MicroBitV2::writeInternal(uint8_t a,uint8_t r,uint8_t v){internal_.beginTransmission(a);internal_.write(r);internal_.write(v);return internal_.endTransmission()==0;}
bool MicroBitV2::beginMotion(){uint8_t id=0;accel_=readInternal(0x19,0x0f,&id,1)&&id==0x33&&writeInternal(0x19,0x20,0x57)&&writeInternal(0x19,0x23,0x88);mag_=readInternal(0x1e,0x4f,&id,1)&&id==0x40&&writeInternal(0x1e,0x60,0x08)&&writeInternal(0x1e,0x62,0x10);return accel_&&mag_;}
static int16_t word(const uint8_t *d){return int16_t(uint16_t(d[0])|(uint16_t(d[1])<<8));}
bool MicroBitV2::acceleration(XYZ &g){uint8_t d[6];if(!accel_||!readInternal(0x19,0xa8,d,6))return false;g={word(d)/16000.0f,word(d+2)/16000.0f,word(d+4)/16000.0f};return true;}
bool MicroBitV2::magneticField(XYZ &uT){uint8_t d[6];if(!mag_||!readInternal(0x1e,0x68,d,6))return false;uT={word(d)*0.15f,word(d+2)*0.15f,word(d+4)*0.15f};return true;}
}
