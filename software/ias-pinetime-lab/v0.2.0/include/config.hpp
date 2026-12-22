#pragma once
#include "ias_model.hpp"
namespace ias {
// Explicit little-endian settings format. Never restore a simulated outage or fault.
constexpr size_t settingsBytes=31;
inline void encodeSettings(const Model& m,uint8_t* b){
    b[0]='I'; b[1]=2; b[2]=static_cast<uint8_t>(m.profile);
    b[3]=m.hr; b[4]=m.battery; put32(b+5,m.steps);
    put16(b+9,m.x); put16(b+11,m.y); put16(b+13,m.z);
    for(size_t i=0;i<metricCount;i++)put32(b+15+i*4,m.period[i]);
}
inline uint32_t get32(const uint8_t* b){
    return uint32_t(b[0])|(uint32_t(b[1])<<8)|(uint32_t(b[2])<<16)|(uint32_t(b[3])<<24);
}
inline bool decodeSettings(Model& m,const uint8_t* b,size_t n){
    if(n!=settingsBytes||b[0]!='I'||b[1]!=2||b[2]>3||b[4]>100)return false;
    Model tmp;
    for(size_t i=0;i<metricCount;i++){
        auto ms=get32(b+15+i*4); if(ms<100||ms>60000)return false;
        tmp.period[i]=ms;
    }
    auto axis=[](const uint8_t* p){return int16_t(p[0]|(uint16_t(p[1])<<8));};
    tmp.x=axis(b+9); tmp.y=axis(b+11); tmp.z=axis(b+13);
    tmp.hr=b[3]; tmp.battery=b[4]; tmp.steps=get32(b+5);
    tmp.select(static_cast<Profile>(b[2])); m=tmp;return true;
}
}
