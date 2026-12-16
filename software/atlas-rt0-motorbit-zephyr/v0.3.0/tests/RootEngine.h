#pragma once
#include <stdint.h>
#include <stddef.h>
#include <string.h>
#include <math.h>
#include "Config.h"

namespace atlas {
struct Packet {
    uint8_t b[20]{};
    Packet(uint8_t dev=0, uint8_t cmd=0, uint8_t id=0) { b[0]=dev; b[1]=cmd; b[2]=id; }
    static uint8_t crc(const uint8_t* p, size_t n=19) {
        uint8_t c=0;
        for (size_t i=0;i<n;i++) { c^=p[i]; for(int j=0;j<8;j++) c=(c&128)?uint8_t((c<<1)^7):uint8_t(c<<1); }
        return c;
    }
    bool valid() const { return b[19]==crc(b); }
    void seal() { b[19]=crc(b); }
    uint32_t u32(int i) const { return uint32_t(b[i])<<24 | uint32_t(b[i+1])<<16 | uint32_t(b[i+2])<<8 | b[i+3]; }
    int32_t i32(int i) const { uint32_t u=u32(i); int32_t v; memcpy(&v,&u,4); return v; }
    uint16_t u16(int i) const { return uint16_t(b[i])<<8 | b[i+1]; }
    void put32(int i,uint32_t v) { for(int j=3;j>=0;j--){ b[i+j]=uint8_t(v);v>>=8;} }
    void put16(int i,uint16_t v) { b[i]=uint8_t(v>>8);b[i+1]=uint8_t(v); }
};

// The only integration seam between the pure protocol engine and board firmware.
struct Output {
    virtual ~Output() = default;
    virtual void send(const Packet& p)=0;
    virtual void log(const char* text)=0;
    virtual void led(uint8_t pattern,uint8_t r,uint8_t g,uint8_t b)=0;
    virtual void renamed(const char* name)=0;
    virtual void disconnect()=0;
};

class RootEngine {
public:
    explicit RootEngine(Output& out): out_(out) { strcpy(name_,ATLAS_DEFAULT_NAME); memset(events_,255,sizeof(events_)); }
    void reset(uint32_t now) {
        motion_={}; marker_={}; sound_={}; x_=y_=0; heading_=90;
        left_=right_=0; stamp_=now; eventId_=0; bumper_=touch_=0;
        memset(events_,255,sizeof(events_)); markerPos_=0; out_.led(0,0,0,0);
    }
    const char* name() const { return name_; }
    double x() const { return x_; }
    double y() const { return y_; }
    double heading() const { return heading_; }
    bool moving() const { return motion_.active || left_!=0 || right_!=0; }
    uint8_t bumper() const { return bumper_; }
    uint8_t touch() const { return touch_; }
    bool enabled(uint8_t dev) const { return dev<128 && (events_[15-dev/8] & (1u<<(dev%8))); }

    void tick(uint32_t now) {
        if(motion_.active) {
            uint32_t elapsed=now-motion_.start;
            double f=elapsed>=motion_.duration?1.0:double(elapsed)/motion_.duration;
            double da=motion_.angle*f;
            double ds=motion_.distance*f;
            x_=motion_.x; y_=motion_.y; heading_=motion_.heading;
            integrate(ds,da);
            if(f>=1.0) finishMotion(now);
        } else if(left_!=0 || right_!=0) {
            double sec=double(uint32_t(now-stamp_))/1000.0;
            integrate((left_+right_)*0.5*sec,(right_-left_)/100.0*sec*180.0/kPi);
        }
        stamp_=now;
        if(marker_.active && uint32_t(now-marker_.start)>=marker_.duration) {
            Packet p(2,0,marker_.id);p.b[3]=markerPos_;emit(p);marker_.active=false;
        }
        if(sound_.active && uint32_t(now-sound_.start)>=sound_.duration) finishSound();
    }

    // Returns false for malformed, unsupported, or out-of-range requests.
    // Unsupported operations are logged, never acknowledged as successfully performed.
    bool receive(const uint8_t* raw,size_t len,uint32_t now) {
        if(len!=20) { out_.log("DROP: packet length must be 20"); return false; }
        Packet q;memcpy(q.b,raw,20);
        if(!q.valid()) { out_.log("DROP: bad CRC");return false; }
        tick(now);
        Packet p(q.b[0],q.b[1],q.b[2]);
        uint8_t d=q.b[0],c=q.b[1];
        if(d==0) {
            switch(c) {
            case 0:
                if(q.b[3]!=0xA5) return unsupported(); // RT0 has no color board.
                p.b[3]=0xA5;p.b[4]=ROOT_FW_MAJOR;p.b[5]=ROOT_FW_MINOR;
                p.b[6]=1;p.b[7]=0;p.b[8]=1;p.b[9]=0;
                p.b[10]=ROOT_PROTOCOL_MAJOR;p.b[11]=ROOT_PROTOCOL_MINOR;emit(p);return true;
            case 1:
                // Names limited to printable ASCII in this bench build.
                for(int i=0;i<16;i++){uint8_t ch=q.b[i+3];if(ch && (ch<32 || ch>126))return unsupported();}
                memcpy(name_,q.b+3,16);
                name_[16]=0;if(!name_[0])strcpy(name_,ATLAS_DEFAULT_NAME);
                out_.renamed(name_);return true;
            case 2: memcpy(p.b+3,name_,strlen(name_));emit(p);return true;
            case 3: reset(now);out_.log("STOP/RESET: simulated pose reset");return true;
            case 6: reset(now);out_.disconnect();return true;
            case 7: for(int i=0;i<16;i++)events_[i]|=q.b[3+i];return true;
            case 9: for(int i=0;i<16;i++)events_[i]&=uint8_t(~q.b[3+i]);events_[15]|=1;return true;
            case 11: memcpy(p.b+3,events_,16);emit(p);return true;
            case 14: memcpy(p.b+3,"ATLAS0000001",12);emit(p);return true;
            case 15: memcpy(p.b+3,"RT00020",7);emit(p);return true;
            default:return unsupported();
            }
        }
        if(d==1) {
            switch(c) {
            case 4:case 6:case 7:
                interruptMotion(now);
                if(c!=7)left_=clampSpeed(q.i32(3));
                if(c==4)right_=clampSpeed(q.i32(7));
                if(c==7)right_=clampSpeed(q.i32(3));
                out_.log("SIM: wheel speeds set");return true;
            case 8:return startMotion(q,now,double(q.i32(3)),0);
            case 12:return startMotion(q,now,0,-double(q.i32(3))/10.0);
            case 15:
                interruptMotion(now);left_=right_=0;x_=y_=0;heading_=90;return true;
            case 16:fillPose(p,now);emit(p);return true;
            case 27: {
                double cw=double(q.i32(3))/10.0;
                return startMotion(q,now,cw*kPi/180.0*double(q.i32(7)),-cw);
            }
            // Gravity compensation and 1.4+ navigation are intentionally unsupported.
            default:return unsupported();
            }
        }
        if(d==2 && c==0) {
            if(q.b[3]>1)return unsupported(); // RT0 has no eraser.
            if(marker_.active){Packet done(2,0,marker_.id);done.b[3]=markerPos_;emit(done);}
            markerPos_=q.b[3];marker_={true,q.b[2],0,now,250};
            out_.log("SIM: pen actuator (no servo connected)");return true;
        }
        if(d==3 && c==2) {
            if(q.b[3]>3)return unsupported();
            out_.led(q.b[3],q.b[4],q.b[5],q.b[6]);return true;
        }
        if(d==5) {
            if(c==1){finishSound();out_.log("SIM: sound stopped");return true;}
            if(c==0) {
                finishSound();uint32_t dur=q.u16(7);sound_={true,q.b[2],0,now,dur};
                out_.log("SIM: timed note (no speaker connected)");tick(now);return true;
            }
            return unsupported(); // Say/sweep are logged until their behavior is implemented.
        }
        if(d==13 && c==1){p.put32(3,now);p.put16(7,lightLeft_);p.put16(9,lightRight_);emit(p);return true;}
        if(d==14 && c==1){batteryPayload(p,now);emit(p);return true;}
        if(d==16 && c==1){p.put32(3,now);p.put16(7,0);p.put16(9,0);p.put16(11,1000);emit(p);return true;}
        return unsupported();
    }
    void stopButton(uint32_t now) { reset(now);Packet p(0,4,eventId_++);emit(p);out_.log("EVENT: stop project"); }
    void bump(uint8_t bits,uint32_t now) { bumper_=bits&0xC0;event(12,bumper_,now); }
    void touched(uint8_t bits,uint32_t now) { touch_=bits&0xF0;event(17,touch_,now); }
    void battery(uint32_t now){if(enabled(14)){Packet p(14,0,eventId_++);batteryPayload(p,now);emit(p);}}
    void light(bool bright,uint32_t now) {
        lightLeft_=lightRight_=bright?800:100;
        if(enabled(13)){Packet p(13,0,eventId_++);p.put32(3,now);p.b[7]=bright?7:4;p.put16(8,lightLeft_);p.put16(10,lightRight_);emit(p);}
    }
private:
    static constexpr double kPi=3.14159265358979323846;
    Output& out_;
    char name_[17]{};
    uint8_t events_[16]{},eventId_=0,bumper_=0,touch_=0,markerPos_=0;
    uint16_t lightLeft_=500,lightRight_=500;
    double x_=0,y_=0,heading_=90,left_=0,right_=0;
    uint32_t stamp_=0;
    struct Timed {bool active=false;uint8_t id=0,cmd=0;uint32_t start=0,duration=0;} marker_,sound_;
    struct Motion {bool active=false;uint8_t id=0,cmd=0;uint32_t start=0,duration=0;double x=0,y=0,heading=90,distance=0,angle=0;} motion_;
    bool unsupported(){out_.log("UNSUPPORTED: request left unanswered; see compatibility table");return false;}
    static double clampSpeed(int32_t v){return v>100?100:v< -100?-100:v;}
    static double wrap(double d){d=fmod(d,360.0);return d<0?d+360.0:d;}
    static int32_t coordinate(double v){if(v>2147483647.0)return INT32_MAX;if(v< -2147483648.0)return INT32_MIN;return int32_t(lround(v));}
    void emit(Packet p){p.seal();out_.send(p);}
    void integrate(double distance,double angle) {
        double h=heading_*kPi/180.0,a=angle*kPi/180.0;
        if(fabs(a)<1e-9){x_+=distance*cos(h);y_+=distance*sin(h);}
        else {double r=distance/a;x_+=r*(sin(h+a)-sin(h));y_-=r*(cos(h+a)-cos(h));}
        heading_=wrap(heading_+angle);
    }
    void fillPose(Packet& p,uint32_t now){p.put32(3,now);p.put32(7,uint32_t(coordinate(x_)));p.put32(11,uint32_t(coordinate(y_)));p.put16(15,uint16_t(lround(wrap(heading_)*10))%3600);}
    void finishMotion(uint32_t now){Packet p(1,motion_.cmd,motion_.id);fillPose(p,now);emit(p);motion_.active=false;left_=right_=0;out_.log("SIM: movement completed");}
    void interruptMotion(uint32_t now){if(motion_.active)finishMotion(now);}
    bool startMotion(const Packet& q,uint32_t now,double distance,double angle) {
        // Bench caps avoid multiday operations and wraparound ambiguity.
        double duration=fmax(fabs(distance)/100.0,fabs(angle)/90.0)*1000.0;
        if(!isfinite(duration)||duration>3600000.0)return unsupported();
        interruptMotion(now);left_=right_=0;
        motion_={true,q.b[2],q.b[1],now,uint32_t(fmax(1.0,ceil(duration))),x_,y_,heading_,distance,angle};
        out_.log("SIM: movement started (virtual pose only)");return true;
    }
    void finishSound(){if(sound_.active){Packet p(5,sound_.cmd,sound_.id);emit(p);sound_.active=false;}}
    void event(uint8_t dev,uint8_t state,uint32_t now){if(enabled(dev)){Packet p(dev,0,eventId_++);p.put32(3,now);p.b[7]=state;emit(p);}}
    void batteryPayload(Packet& p,uint32_t now){p.put32(3,now);p.put16(7,4000);p.b[9]=100;}
};
}
