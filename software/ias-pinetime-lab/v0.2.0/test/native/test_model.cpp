#include "config.hpp"
#include "gatt_profile.hpp"
#include <cassert>
#include <cstdio>
#include <cstring>
using namespace ias;
void checkPacket(const Packet& actual,const uint8_t* expected,size_t n){
    assert(actual.size==n);assert(memcmp(actual.bytes,expected,n)==0);
}
int main(){
    Model m;
    Model snap; snap.steps=UINT32_MAX;snap.x=INT16_MIN;snap.y=INT16_MAX;
    snap.period[3]=60000;snap.paused=15;snap.fault=7;
    uint8_t buf[settingsBytes];encodeSettings(snap,buf);
    Model restored;
    assert(decodeSettings(restored,buf,sizeof(buf)));
    assert(restored.steps==UINT32_MAX && restored.x==INT16_MIN && restored.y==INT16_MAX);
    assert(!restored.paused&&!restored.fault&&restored.period[3]==60000);
    buf[4]=101;assert(!decodeSettings(restored,buf,sizeof(buf)));
    assert(serviceCount==12);
    size_t n=0;for(const auto& s:services)n+=s.count;assert(n==38);
    const uint8_t hr[]={0,72},bat[]={85},steps[]={0xe8,3,0,0},xyz[]={0,0,0,0,0,4};
    checkPacket(m.packet(Metric::Hr),hr,2);checkPacket(m.packet(Metric::Battery),bat,1);
    checkPacket(m.packet(Metric::Steps),steps,4);checkPacket(m.packet(Metric::Motion),xyz,6);
    assert(command(m,"set hr 75").ok);const uint8_t h75[]={0,75};checkPacket(m.packet(Metric::Hr),h75,2);
    assert(command(m,"set steps 4294967295").ok);const uint8_t full[]={255,255,255,255};checkPacket(m.packet(Metric::Steps),full,4);
    assert(command(m,"set motion -32768 32767 -1024").ok);const uint8_t sig[]={0,128,255,127,0,252};checkPacket(m.packet(Metric::Motion),sig,6);
    assert(!command(m,"set motion 1 2 40000").ok);checkPacket(m.packet(Metric::Motion),sig,6);
    assert(!command(m,"set battery 101").ok&&m.battery==85);
    assert(!command(m,"set steps -1").ok&&m.steps==UINT32_MAX);
    assert(!command(m,"set steps 9999999999999999999999999").ok);
    assert(!command(m,"set hr 75x").ok&&m.hr==75);
    assert(!command(m,"set hr 75 extra").ok);
    assert(!command(m,"drop -1").ok);
    assert(!command(m,"period motion 99").ok);
    assert(command(m,"period motion 100").ok&&m.period[index(Metric::Motion)]==100);
    assert(command(m,"pause all").ok&&m.paused==15);
    assert(command(m,"resume steps").ok&&!m.isPaused(Metric::Steps)&&m.isPaused(Metric::Hr));
    assert(command(m,"invalid hr").ok&&m.hasFault(Metric::Hr));
    assert(Model::invalidPacket(Metric::Hr).size==1);
    assert(Model::invalidPacket(Metric::Battery).bytes[0]==101);
    assert(Model::invalidPacket(Metric::Steps).size==3);
    assert(Model::invalidPacket(Metric::Motion).size==5);
    assert(command(m,"drop 10").action==Action::Drop&&command(m,"drop 10").arg==10000);
    assert(command(m,"radio off").action==Action::RadioOff);
    assert(command(m,"radio on").action==Action::RadioOn);
    assert(command(m,"reset").ok&&m.steps==1000&&m.paused==0&&m.fault==0);
    assert(command(m,"profile walk").ok);
    for(int i=0;i<600;++i)m.advance(100);
    assert(m.steps==1090);
    assert(command(m,"profile exercise").ok);m.advance(60000);assert(m.steps==1210);
    assert(command(m,"profile idle").ok);m.advance(60000);assert(m.steps==1210&&m.hr==72&&m.z==1024);
    assert(command(m,"set steps 4294967294").ok);assert(command(m,"profile exercise").ok);m.advance(60000);assert(m.steps==UINT32_MAX);
    assert(command(m,"set steps 0").ok&&m.steps==0);
    assert(elapsed(20u,UINT32_MAX-9u,30u));assert(!elapsed(19u,UINT32_MAX-9u,30u));
    assert(command(m,"   status  ").action==Action::Status);
    assert(command(m,"save").action==Action::Save);
    assert(command(m,"  save  ").action==Action::Save);
    assert(command(m,"forget").action==Action::Forget);
    assert(command(m,"  forget ").action==Action::Forget);
    assert(!command(m,"save extra").ok);
    assert(!command(m,"one two three four five six seven eight").ok);
    char verylong[200];memset(verylong,'x',199);verylong[199]=0;assert(!command(m,verylong).ok);
    puts("PASS: manifest size, encoding, signed extrema, strict commands, faults, cadence, counter saturation, wrap-safe timer");
}
