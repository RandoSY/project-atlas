#include "RootPacket.h"
#include <cassert>
#include <iostream>
using namespace atlas::root;
int main(){const uint8_t s[]={'1','2','3','4','5','6','7','8','9'};assert(Packet::crc(s,9)==0xf4);Packet p(1,4,42);p.put32(3,uint32_t(-100));p.put32(7,100);p.seal();Packet q;assert(q.decode(p.b,20));assert(q.b[2]==42&&q.i32(3)==-100&&q.i32(7)==100);assert(!q.decode(p.b,19));p.b[9]^=1;assert(!q.decode(p.b,20));assert(clampSpeed(-1000)==-100&&clampSpeed(1000)==100);assert(pwmFor(100,0,60)==0&&pwmFor(-50,100,60)==-30&&pwmFor(100,50,60)==60);Packet r(16,1,8);r.put16(7,uint16_t(int16_t(-1000)));assert(r.u16(7)==64536);std::cout<<"PASS: ROOT CRC-8, frame size, request ID, big-endian signed values, calibrated PWM bounds\n";}
