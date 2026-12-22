#pragma once
#include <stdint.h>
#include <stddef.h>
#include <string.h>
#include <stdlib.h>
#include <errno.h>
#include <limits.h>

namespace ias {
enum class Metric : uint8_t { Hr, Battery, Steps, Motion, Count };
constexpr size_t metricCount = static_cast<size_t>(Metric::Count);
inline size_t index(Metric m) { return static_cast<size_t>(m); }
inline const char* metricName(Metric m) {
    const char* names[] = {"hr", "battery", "steps", "motion"};
    return index(m)<metricCount ? names[index(m)] : "?";
}
inline bool metricFrom(const char* s, Metric& m) {
    for(size_t i=0;i<metricCount;++i) if(strcmp(s,metricName(static_cast<Metric>(i)))==0) {m=static_cast<Metric>(i); return true;}
    return false;
}
enum class Profile : uint8_t { Manual, Idle, Walk, Exercise };
inline const char* profileName(Profile p) {
    switch(p) {case Profile::Manual:return "manual"; case Profile::Idle:return "idle"; case Profile::Walk:return "walk"; case Profile::Exercise:return "exercise";}
    return "?";
}
struct Packet { uint8_t bytes[6]{}; size_t size=0; };
inline void put16(uint8_t* out,uint16_t v){out[0]=v&255;out[1]=(v>>8)&255;}
inline void put32(uint8_t* out,uint32_t v){for(uint8_t i=0;i<4;++i)out[i]=(v>>(8*i))&255;}
inline bool elapsed(uint32_t now,uint32_t start,uint32_t duration){return static_cast<uint32_t>(now-start)>=duration;}

struct Model {
    uint8_t hr=72, battery=85;
    uint32_t steps=1000;
    int16_t x=0,y=0,z=1024;
    Profile profile=Profile::Manual;
    uint32_t period[metricCount]={1000,10000,1000,200};
    uint8_t paused=0, fault=0;
    uint32_t phaseMs=0;
    // Accumulate step-milliseconds, so 90 steps/min produces exactly 90 per minute.
    uint32_t stepRemainder=0;
    void reset(){*this=Model{};}
    void select(Profile p) {
        profile=p;phaseMs=0;stepRemainder=0;
        if(p==Profile::Idle){hr=72;x=0;y=0;z=1024;}
        if(p==Profile::Walk){hr=90;x=0;y=0;z=1024;}
        if(p==Profile::Exercise){hr=120;x=0;y=0;z=1024;}
    }
    void advance(uint32_t ms) {
        if(profile==Profile::Manual) return;
        // Use modulo phase; supports millis rollover without long catch-up loops.
        phaseMs=(phaseMs+(ms%60000u))%60000u;
        if(profile==Profile::Idle){hr=72;x=0;y=0;z=1024;return;}
        const uint32_t cadence=profile==Profile::Walk?90u:120u;
        const uint64_t total=static_cast<uint64_t>(stepRemainder)+static_cast<uint64_t>(ms)*cadence;
        const uint64_t added=total/60000u; stepRemainder=static_cast<uint32_t>(total%60000u);
        // Counter saturates instead of overflowing; explicit "set steps 0" tests day reset.
        steps=added>UINT32_MAX-steps?UINT32_MAX:steps+static_cast<uint32_t>(added);
        static constexpr int16_t wave[8]={0,180,300,180,0,-180,-300,-180};
        uint32_t cycle=60000u/cadence; uint32_t i=((phaseMs%cycle)*8u)/cycle;
        int16_t a=wave[i];if(profile==Profile::Exercise)a=static_cast<int16_t>(a*2);
        x=a;y=static_cast<int16_t>(a/2);z=static_cast<int16_t>(1024+a/3);
        hr=static_cast<uint8_t>((profile==Profile::Walk?90:120)+(phaseMs/1000u)%5u);
    }
    Packet packet(Metric m) const {
        Packet p;
        switch(m){
        case Metric::Hr: p.bytes[0]=0;p.bytes[1]=hr;p.size=2;break;
        case Metric::Battery:p.bytes[0]=battery;p.size=1;break;
        case Metric::Steps:put32(p.bytes,steps);p.size=4;break;
        case Metric::Motion:put16(p.bytes,static_cast<uint16_t>(x));put16(p.bytes+2,static_cast<uint16_t>(y));put16(p.bytes+4,static_cast<uint16_t>(z));p.size=6;break;
        default:break;
        }
        return p;
    }
    static Packet invalidPacket(Metric m) {
        Packet p;
        // One invalid notification; reads always retain normal encoding.
        if(m==Metric::Hr){p.bytes[0]=1;p.size=1;} // flags indicate uint16 but missing value
        else if(m==Metric::Battery){p.bytes[0]=101;p.size=1;}
        else if(m==Metric::Steps){p.size=3;}
        else if(m==Metric::Motion){p.size=5;}
        return p;
    }
    bool isPaused(Metric m) const{return (paused&(1u<<index(m)))!=0;}
    bool hasFault(Metric m) const{return (fault&(1u<<index(m)))!=0;}
};

enum class Action : uint8_t { None, Help, Status, Publish, RadioOn, RadioOff, Drop, Reboot, Save, Forget };
struct Result { bool ok; Action action; uint32_t arg; const char* message; };
inline Result good(Action a=Action::None,uint32_t v=0,const char* msg="ok"){return {true,a,v,msg};}
inline Result error(const char* msg){return {false,Action::None,0,msg};}
// strtoll allows explicit bounds, including uint32 and int16 ranges.
inline bool integer(const char* s,int64_t lo,int64_t hi,int64_t& v) {
    if(!s||!*s)return false;
    char* end=nullptr;errno=0;long long q=strtoll(s,&end,10);
    if(errno==ERANGE||end==s||*end||q<lo||q>hi)return false;
    v=q;return true;
}
// Mutations occur only after complete command validation.
inline Result command(Model& m,const char* input) {
    if(!input||strlen(input)>127)return error("line too long");
    char buf[128];strcpy(buf,input);char* tokens[7];size_t n=0;
    char* cursor=buf;
    while(*cursor){
        while(*cursor && strchr(" \t\r\n",*cursor))++cursor;
        if(!*cursor)break;
        if(n==7)return error("too many arguments");
        tokens[n++]=cursor;
        while(*cursor && !strchr(" \t\r\n",*cursor))++cursor;
        if(*cursor)*cursor++='\0';
    }
    if(!n)return good();
    auto eq=[&](size_t i,const char* s){return i<n&&strcmp(tokens[i],s)==0;};
    int64_t a,b,c;Metric metric=Metric::Hr;
    if(n==1){
        if(eq(0,"help"))return good(Action::Help);
        if(eq(0,"status"))return good(Action::Status);
        if(eq(0,"publish"))return good(Action::Publish);
        if(eq(0,"reset")){m.reset();return good(Action::Publish);}
        if(eq(0,"reboot"))return good(Action::Reboot);
        if(eq(0,"save"))return good(Action::Save);
        if(eq(0,"forget"))return good(Action::Forget);
    }
    if(eq(0,"profile")&&n==2) {
        Profile p;
        if(eq(1,"manual"))p=Profile::Manual;
        else if(eq(1,"idle"))p=Profile::Idle;
        else if(eq(1,"walk"))p=Profile::Walk;
        else if(eq(1,"exercise"))p=Profile::Exercise;
        else return error("unknown profile");
        m.select(p);return good(Action::Publish);
    }
    if(eq(0,"set")&&n>=3){
        if(eq(1,"hr")&&n==3&&integer(tokens[2],0,255,a)){m.hr=static_cast<uint8_t>(a);m.select(Profile::Manual);return good(Action::Publish);}
        if(eq(1,"battery")&&n==3&&integer(tokens[2],0,100,a)){m.battery=static_cast<uint8_t>(a);return good(Action::Publish);}
        if(eq(1,"steps")&&n==3&&integer(tokens[2],0,UINT32_MAX,a)){m.steps=static_cast<uint32_t>(a);m.stepRemainder=0;return good(Action::Publish);}
        if(eq(1,"motion")&&n==5&&integer(tokens[2],INT16_MIN,INT16_MAX,a)&&integer(tokens[3],INT16_MIN,INT16_MAX,b)&&integer(tokens[4],INT16_MIN,INT16_MAX,c)){m.x=a;m.y=b;m.z=c;m.select(Profile::Manual);return good(Action::Publish);}
        return error("bad metric, argument count or range");
    }
    if((eq(0,"pause")||eq(0,"resume"))&&n==2){
        uint8_t mask;
        if(eq(1,"all"))mask=(1u<<metricCount)-1u;
        else if(metricFrom(tokens[1],metric))mask=1u<<index(metric);
        else return error("unknown metric");
        if(eq(0,"pause"))m.paused|=mask;else m.paused&=static_cast<uint8_t>(~mask);
        return good();
    }
    if(eq(0,"invalid")&&n==2&&metricFrom(tokens[1],metric)){
        m.fault|=1u<<index(metric);return good(Action::Publish);
    }
    if(eq(0,"period")&&n==3&&metricFrom(tokens[1],metric)&&integer(tokens[2],100,60000,a)){
        m.period[index(metric)]=static_cast<uint32_t>(a);return good();
    }
    if(eq(0,"radio")&&n==2){
        if(eq(1,"on"))return good(Action::RadioOn);
        if(eq(1,"off"))return good(Action::RadioOff);
    }
    if(eq(0,"drop")&&n==2&&integer(tokens[1],1,3600,a))return good(Action::Drop,static_cast<uint32_t>(a)*1000u);
    return error("unknown command or invalid arguments; help");
}
} // namespace ias
