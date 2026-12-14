#pragma once
#include <stdint.h>
#include <stddef.h>
#include <string.h>
namespace atlas { namespace root {
// Public SAM Root protocol: 20 bytes, big endian, CRC-8/0x07, init 0.
struct Packet {
 uint8_t b[20]={};
 Packet()=default;
 Packet(uint8_t dev,uint8_t cmd,uint8_t id){b[0]=dev;b[1]=cmd;b[2]=id;}
 static uint8_t crc(const uint8_t *p,size_t n){uint8_t c=0;while(n--){c^=*p++;for(int i=0;i<8;i++)c=(c&0x80)?uint8_t((c<<1)^7):uint8_t(c<<1);}return c;}
 bool decode(const uint8_t *p,size_t n){if(n!=20||crc(p,19)!=p[19])return false;memcpy(b,p,20);return true;}
 void seal(){b[19]=crc(b,19);}
 uint16_t u16(unsigned i)const{return uint16_t(uint16_t(b[i])<<8|b[i+1]);}
 uint32_t u32(unsigned i)const{return uint32_t(b[i])<<24|uint32_t(b[i+1])<<16|uint32_t(b[i+2])<<8|b[i+3];}
 int32_t i32(unsigned i)const{uint32_t u=u32(i);return u<=0x7fffffffU?int32_t(u):int32_t(int64_t(u)-0x100000000LL);}
 void put16(unsigned i,uint16_t v){b[i]=uint8_t(v>>8);b[i+1]=uint8_t(v);}
 void put32(unsigned i,uint32_t v){b[i]=uint8_t(v>>24);b[i+1]=uint8_t(v>>16);b[i+2]=uint8_t(v>>8);b[i+3]=uint8_t(v);}
 void putText(const char *s,unsigned max=16){for(unsigned i=0;i<max&&i<16&&s[i];++i)b[3+i]=uint8_t(s[i]);}
};
inline int clampSpeed(int32_t v){return v<-100?-100:(v>100?100:int(v));}
// Map a commanded velocity to PWM only after the user calibrates the chassis.
inline int pwmFor(int v,int mmPerSecAtMax,int maxPwm){if(mmPerSecAtMax<=0||maxPwm<=0)return 0;int duty=clampSpeed(v)*maxPwm/mmPerSecAtMax;return duty<-maxPwm?-maxPwm:(duty>maxPwm?maxPwm:duty);}
}}
