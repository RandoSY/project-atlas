#pragma once
#include <stdint.h>
namespace atlas {
enum class MotorChannel : uint16_t { M1=0, M2=1, All=1000 };
enum class MotorDirection : uint8_t { Forward=0, Backward=1 };
enum class ServoChannel : uint16_t { S1=1,S2=2,S3=3,S4=4,All=1000 };
enum class RgbColors : uint32_t { Red=0xff0000, Orange=0xffa500, Yellow=0xffff00, Green=0x00ff00, Blue=0x0000ff, Indigo=0x4b0082, Violet=0x8a2be2, Purple=0xff00ff, White=0xffffff, Black=0 };
class RekaProtocol {
public:
 static constexpr uint8_t address=0x08;
 enum Register : uint8_t { Revision=0, Servo1=1,Servo2,Servo3,Servo4,M1A,M1B,M2A,M2B,LowUpper,LowLower,OverThreshold,Vin,Power,LowBattery,OverVoltage };
 enum class Error : uint8_t { None, InvalidArgument, BusWrite, BusRead };
 virtual ~RekaProtocol() = default;
 virtual bool i2cRead(uint8_t reg,uint8_t &v)=0;
 virtual bool i2cWrite(uint8_t reg,uint8_t v)=0;
 static int limit(int v,int lo,int hi){return v<lo?lo:(v>hi?hi:v);}
 static uint8_t servoCode(int degrees){return uint8_t(50+limit(degrees,0,180)*20/18);}
 static uint32_t rgb(int r,int g,int b){return (uint32_t(limit(r,0,255))<<16)|(uint32_t(limit(g,0,255))<<8)|uint32_t(limit(b,0,255));}
 static uint32_t colors(RgbColors c){return static_cast<uint32_t>(c);}
 bool firmwareRevision(uint8_t &v){return i2cRead(Revision,v);}
 bool readVin(float &v){uint8_t raw;if(!i2cRead(Vin,raw))return false;v=raw/10.0f;return true;}
 bool isPowerOn(bool &v){return state(Power,v);}
 bool isLowBatt(bool &v){return state(LowBattery,v);}
 bool isOvervoltage(bool &v){return state(OverVoltage,v);}
 bool brakeMotor(MotorChannel m){return runMotor(m,MotorDirection::Forward,0);}
 bool runMotor(MotorChannel m,MotorDirection d,int speed){
  if(d!=MotorDirection::Forward && d!=MotorDirection::Backward)return invalid();
  if(m==MotorChannel::All){bool a=motor(5,d,speed);Error e=error_;bool b=motor(7,d,speed);if(!a)error_=e;return a&&b;}
  if(m==MotorChannel::M1)return motor(5,d,speed);
  if(m==MotorChannel::M2)return motor(7,d,speed);
  return invalid();
 }
 bool disableServo(ServoChannel s){return servo(s,0);}
 bool setServoPosition(ServoChannel s,int degrees){return servo(s,servoCode(degrees));}
 bool stopAll(){bool a=brakeMotor(MotorChannel::All);Error e=error_;bool b=disableServo(ServoChannel::All);if(!a)error_=e;return a&&b;}
 Error lastError()const{return error_;}
protected:
 Error error_=Error::None;
 bool invalid(){error_=Error::InvalidArgument;return false;}
private:
 bool state(uint8_t reg,bool &v){uint8_t raw;if(!i2cRead(reg,raw))return false;v=raw!=0;return true;}
 bool motor(uint8_t reg,MotorDirection d,int s){
  const uint8_t speed=uint8_t(limit(s,0,255));
  // Deliberate break-before-make: clear inactive input before energizing active input.
  const uint8_t inactive=d==MotorDirection::Forward?reg+1:reg;
  const uint8_t active=d==MotorDirection::Forward?reg:reg+1;
  if(!i2cWrite(inactive,0)){i2cWrite(active,0);error_=Error::BusWrite;return false;}
  if(!i2cWrite(active,speed)){i2cWrite(inactive,0);i2cWrite(active,0);error_=Error::BusWrite;return false;}
  return true;
 }
 bool servo(ServoChannel s,uint8_t code){
  if(s==ServoChannel::All){bool ok=true;for(uint8_t i=1;i<=4;i++){if(!i2cWrite(i,code))ok=false;}if(!ok)error_=Error::BusWrite;return ok;}
  auto n=static_cast<uint16_t>(s);if(n<1||n>4)return invalid();return i2cWrite(uint8_t(n),code);
 }
};
}
