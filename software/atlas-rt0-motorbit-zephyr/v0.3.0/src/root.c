#include "root.h"
#include <string.h>
#include <math.h>
#define PI 3.14159265358979323846f

static float clamp(float x, float l, float h) {
    return fminf(h, fmaxf(l, x));
}

uint8_t root_crc(const uint8_t *b, size_t n) {
    uint8_t c = 0;
    while (n--) {
        c^=*b++;
        for (int i = 0;i<8;i++)c = (uint8_t)((c<<1)^((c&128)?7:0));
    }
    return c;
}

uint16_t be16(const uint8_t*p) {
    return ((uint16_t)p[0]<<8)|p[1];
}

int32_t be32(const uint8_t*p) {
    return (int32_t)(((uint32_t)p[0]<<24)|((uint32_t)p[1]<<16)|((uint32_t)p[2]<<8)|p[3]);
}

void put16(uint8_t*p, uint16_t v) {
    p[0] = v>>8;
    p[1] = v;
}

void put32(uint8_t*p, uint32_t v) {
    p[0] = v>>24;
    p[1] = v>>16;
    p[2] = v>>8;
    p[3] = v;
}

static Packet response(const Packet *q) {
    Packet p = {{0}};
    memcpy(p.b, q->b, 3);
    return p;
}

static void send(Root*r, Packet*p) {
    p->b[19] = root_crc(p->b, 19);
    if (r->connected&&r->hal.send)r->hal.send(p);
}

static bool enabled(Root*r, unsigned dev) {
    return dev==0||(r->events[15-dev/8]&(1U<<(dev%8)));
}

static Packet event(Root*r, uint8_t d, uint8_t c) {
    Packet p = {{d, c, r->eid++}};
    put32(p.b+3, r->now);
    return p;
}

// Wire coordinates are millimetres with heading in tenths of a degree.
// The initial +Y direction makes a clockwise quarter turn land on +X.
static void pose(Root*r, Packet*p) {
    put32(p->b+3, r->now);
    put32(p->b+7, (uint32_t)(int32_t)lroundf(r->x));
    put32(p->b+11, (uint32_t)(int32_t)lroundf(r->y));
    put16(p->b+15, (uint16_t)((int)lroundf(r->heading*1800/PI)%3600+3600)%3600);
}

static void reset_pose(Root*r) {
    r->x = r->y = 0;
    r->heading = PI/2;
}

static void motor_zero(Root*r) {
    r->speed[0] = r->speed[1] = r->duty[0] = r->duty[1] = r->integral[0] = r->integral[1] = 0;
    r->stall_since[0] = r->stall_since[1] = 0;
    r->hal.motors(0, 0);
}

static void finish_motion(Root*r, bool reply) {
    motor_zero(r);
    if (r->motion&&reply) {
        Packet p = response(&r->move_req);
        pose(r, &p);
        send(r, &p);
    }
    r->motion = false;
}

static void finish_sound(Root*r, bool reply) {
    r->hal.tone(0, 0);
    if (r->sound&&reply) {
        Packet p = response(&r->sound_req);
        send(r, &p);
    }
    r->sound = false;
}

static void finish_pen(Root*r, bool reply) {
    if (r->pen_busy&&reply) {
        Packet p = response(&r->pen_req);
        p.b[3] = r->pen;
        send(r, &p);
    }
    r->pen_busy = false;
}

static void stop_all(Root*r, bool reply) {
    finish_motion(r, reply);
    finish_sound(r, reply);
    finish_pen(r, reply);
    r->pending_sweep = false;
    r->pen = 0;
    r->hal.marker(0);
    r->hal.led(0, 0, 0, 0);
}

void root_init(Root*r, HAL h, float track, float mmL, float mmR, bool measured) {
    memset(r, 0, sizeof *r);
    r->hal = h;
    r->wheelbase = track;
    r->mm_per_count[0] = mmL;
    r->mm_per_count[1] = mmR;
    r->measured = measured;
    r->gravity_mode = 2;
    r->gravity_amount = 500;
    memset(r->events, 255, 16);
    strcpy(r->name,"ATLAS-RT0");
    reset_pose(r);
    stop_all(r, false);
}

void root_connect(Root*r, bool on, uint32_t now) {
    r->connected = false;
    stop_all(r, false);
    r->armed = false;
    r->connected = on;
    r->now = r->last = now;
    r->eid = 0;
    reset_pose(r);
    memset(r->events, 255, 16);
    r->prev_bump = r->prev_touch = 0;
    r->prev_light = 0;
    r->prev_pct = 255;
    r->prev_stop = false;
}

void root_arm(Root*r, bool arm) {
    if (!arm) {
        finish_motion(r, true);
    }
    r->armed = arm&&r->connected;
}

// Convert each finite motion into two wheel travel goals. Complete only
// after both have reached tolerance or an interruption has stopped the drive.
static void begin_move(Root*r, const Packet*q, float dl, float dr) {
    finish_motion(r, true);
    if (!r->armed) {
        return;
    }
    r->move_req = *q;
    r->motion = true;
    r->started = r->now;
    r->goal[0] = r->total[0]+clamp(dl, -10000, 10000);
    r->goal[1] = r->total[1]+clamp(dr, -10000, 10000);
    r->limit = (uint32_t)(3000+fminf(10000, fmaxf(fabsf(dl), fabsf(dr)))*1000/30);
    if (r->limit>180000)r->limit = 180000;
}

// Note packets use Hz. Sweep packets use millihertz. Phrase audio is
// approximated by a timed chirp and cannot reproduce the original voice.
static void start_audio(Root*r, const Packet*q) {
    finish_sound(r, true);
    r->sound_req = *q;
    r->sound_start = r->now;
    r->sound = true;
    r->attack = r->release = r->mod = r->modrate = 0;
    r->volume = 255;
    if (q->b[1]==0) {
        r->f0 = r->f1 = (uint32_t)be32(q->b+3);
        r->sound_duration = be16(q->b+7);
    }
    else if (q->b[1]==5) {
        r->f0 = (uint32_t)be32(q->b+3)/1000;
        r->f1 = (uint32_t)be32(q->b+7)/1000;
        r->sound_duration = be16(q->b+11);
        r->attack = q->b[13];
        r->release = q->b[14];
        r->volume = q->b[15];
        r->mod = q->b[16];
        r->modrate = q->b[17];
    }
    else {
        r->f0 = 440;
        r->f1 = 880;
        unsigned n = 0;
        while (n<16&&q->b[3+n])n++;
        r->sound_duration = n*95;
    }
    r->sound_end = r->now+r->sound_duration;
    if (!r->sound_duration)finish_sound(r, true);
}

// Called by the control thread after transport framing. The packet ID belongs
// to the host and must survive asynchronous completion and interruptions.
bool root_receive(Root*r, const Packet*q, uint32_t now) {
    if (root_crc(q->b, 19)!=q->b[19]) {
        r->invalid++;
        return false;
    }
    if (!r->connected)return false;
    r->now = now;
    const uint8_t *b = q->b;
    Packet p = response(q);
    uint8_t *o = p.b;
    float a = (float)be32(b+3);
    switch (b[0]) {
        case 0:
        switch (b[1]) {
            case 0: if (b[3]!=0xa5) {
                break;
            }
            o[3] = 0xa5;
            o[4] = 2;
            o[5] = 7;
            o[6] = 1;
            o[8] = 1;
            o[10] = 1;
            o[11] = 3;
            send(r, &p);
            return true;
            case 1:for (int i = 3;i<19;i++)if (b[i]&&(b[i]<32||b[i]>126))return false;
            memcpy(r->name, b+3, 16);
            r->name[16] = 0;
            if(!r->name[0])strcpy(r->name,"ATLAS-RT0");
            return true;
            case 2:memcpy(o+3, r->name, 16);
            send(r, &p);
            return true;
            case 3:stop_all(r, false);
            reset_pose(r);
            r->eid = 0;
            memset(r->events, 255, 16);
            return true;
            case 6:stop_all(r, false);
            r->hal.disconnect();
            return true;
            case 7:case 9:for (int i = 0;i<16;i++)if (b[1]==7)r->events[i]|=b[i+3];
            else r->events[i]&=~b[i+3];
            r->events[15]|=1;
            return true;
            case 11:memcpy(o+3, r->events, 16);
            send(r, &p);
            return true;
            case 14:memcpy(o+3,"ATLAS0000001",12);
            send(r, &p);
            return true;
            case 15:memcpy(o+3,"RT00020",7);
            send(r, &p);
            return true;
        }
        break;
        case 1:
        switch (b[1]) {
            case 4:case 6:case 7: {
                if (!r->armed)return false;
                float l = r->speed[0], rr = r->speed[1];
                finish_motion(r, true);
                if (b[1]!=7)l = clamp(a, -100, 100);
                if (b[1]==4)rr = clamp((float)be32(b+7), -100, 100);
                else if (b[1]==7)rr = clamp(a, -100, 100);
                r->speed[0] = l;
                r->speed[1] = rr;
                r->last_move = now;
                return true;
            }
            case 8:begin_move(r, q, a, a);
            return r->armed;
            case 12: {
                float d = clamp(a, -36000, 36000)*PI/1800*r->wheelbase/2;
                begin_move(r, q, d, -d);
                return r->armed;
            }
            case 13:r->gravity_mode = b[3];
            r->gravity_amount = be16(b+4);
            return true;
            /* no vertical driving */
            case 15:finish_motion(r, true);
            reset_pose(r);
            return true;
            case 16:pose(r, &p);
            send(r, &p);
            return true;
            case 27: {
                float theta = clamp(a, -36000, 36000)*PI/1800;
                float radius = clamp((float)be32(b+7), -10000, 10000);
                begin_move(r, q, theta*(radius+r->wheelbase/2), theta*(radius-r->wheelbase/2));
                return r->armed;
            }
        }
        break;
        case 2:if (b[1]==0&&b[3]<=1) {
            finish_pen(r, true);
            r->pen = b[3];
            r->pen_req = *q;
            r->pen_end = now+400;
            r->pen_busy = true;
            r->hal.marker(r->pen);
            return true;
        }
        break;
        case 3:if (b[1]==2&&b[3]<=3) {
            r->led_state = b[3];
            memcpy(r->led_rgb, b+4, 3);
            r->hal.led(b[3], b[4], b[5], b[6]);
            return true;
        }
        break;
        case 5:if (b[1]==1) {
            finish_sound(r, true);
            r->pending_sweep = false;
            return true;
        }
        if (b[1]==0||b[1]==4||b[1]==5) {
            if (b[1]==5&&b[18]&&r->sound) {
                r->sweep_req = *q;
                r->pending_sweep = true;
            }
            else {
                r->pending_sweep = false;
                start_audio(r, q);
            }
            return true;
        }
        break;
        case 13:if (b[1]==1&&r->s.light_ok) {
            put32(o+3, now);
            put16(o+7, r->s.light[0]);
            put16(o+9, r->s.light[1]);
            send(r, &p);
            return true;
        }
        break;
        case 14:if (b[1]==1&&r->s.battery_ok) {
            put32(o+3, now);
            put16(o+7, r->s.mv);
            o[9] = r->s.pct;
            send(r, &p);
            return true;
        }
        break;
        case 16:if (b[1]==1&&r->s.accel_ok) {
            put32(o+3, now);
            for (int i = 0;i<3;i++)put16(o+7+2*i, (uint16_t)r->s.accel[i]);
            send(r, &p);
            return true;
        }
        break;
    }
    r->unsupported++;
    return false;
}

static void stall(Root*r, int i, int cause) {
    if (enabled(r, 1)) {
        Packet e = event(r, 1, 29);
        e.b[7] = i;
        e.b[8] = cause;
        send(r, &e);
    }
    finish_motion(r, true);
    r->armed = false;
}

// Emit transitions only. A disabled event mask never disables local stops.
static void sensor_events(Root*r, const Sensors*s) {
    if (s->stop&&!r->prev_stop) {
        stop_all(r, true);
        r->armed = false;
        reset_pose(r);
        Packet p = event(r, 0, 4);
        send(r, &p);
    }
    r->prev_stop = s->stop;
    if (s->bump_ok&&s->bump!=r->prev_bump) {
        if (enabled(r, 12)) {
            Packet p = event(r, 12, 0);
            p.b[7] = s->bump;
            send(r, &p);
        }
        r->prev_bump = s->bump;
    }
    if (s->touch_ok&&s->touch!=r->prev_touch) {
        if (enabled(r, 17)) {
            Packet p = event(r, 17, 0);
            p.b[7] = s->touch;
            send(r, &p);
        }
        r->prev_touch = s->touch;
    }
    if (s->light_ok) {
        uint8_t state = (s->light[0]>450?2:0)+(s->light[1]>450?1:0)+4;
        if (state!=r->prev_light) {
            if (enabled(r, 13)) {
                Packet p = event(r, 13, 0);
                p.b[7] = state;
                put16(p.b+8, s->light[0]);
                put16(p.b+10, s->light[1]);
                send(r, &p);
            }
            r->prev_light = state;
        }
    }
    if (s->battery_ok&&(r->prev_pct==255||r->prev_pct>s->pct+10)) {
        if (enabled(r, 14)) {
            Packet p = event(r, 14, 0);
            put16(p.b+7, s->mv);
            p.b[9] = s->pct;
            send(r, &p);
        }
        r->prev_pct = s->pct;
    }
}

// Integrate the previous interval before choosing the next PWM duty.
// With no encoders this is a prediction based on commanded speed.
// Measured mode takes signed deltas and uses independent PI wheel loops.
void root_tick(Root*r, uint32_t now, int32_t cl, int32_t cr, const Sensors*s) {
    uint32_t elapsed = now-r->last;
    r->now = now;
    r->last = now;
    r->s = *s;
    float dt = elapsed/1000.0f;
    if (dt<=0)return;
    if (dt>0.1f) {
        finish_motion(r, true);
        r->armed = false;
        dt = 0.1f;
    }
    float dl = r->measured?cl*r->mm_per_count[0]:r->speed[0]*dt, dr = r->measured?cr*r->mm_per_count[1]:r->speed[1]*dt;
    if (r->motion&&!r->measured) {
        float l = r->goal[0]-r->total[0], h = r->goal[1]-r->total[1];
        if (fabsf(dl)>fabsf(l))dl = l;
        if (fabsf(dr)>fabsf(h))dr = h;
    }
    float dh = (dr-dl)/r->wheelbase, d = (dl+dr)/2;
    r->x+=d*cosf(r->heading+dh/2);
    r->y+=d*sinf(r->heading+dh/2);
    r->heading = fmodf(r->heading+dh, 2*PI);
    r->total[0]+=dl;
    r->total[1]+=dr;
    if (!r->connected) {
        motor_zero(r);
        return;
    }
    sensor_events(r, s);
    if (!r->armed||s->stop||s->bump||(s->range_ok&&s->range_mm<100&&(r->speed[0]+r->speed[1]>0))) {
        if (r->motion||r->speed[0]||r->speed[1])finish_motion(r, true);
    }
    if (r->motion) {
        if (now-r->started>r->limit) {
            stall(r, 0, 5);
        }
        else {
            float rem[2] = {r->goal[0]-r->total[0], r->goal[1]-r->total[1]};
            float large = fmaxf(fabsf(rem[0]), fabsf(rem[1]));
            if (large<(r->measured?1.5f:0.001f))finish_motion(r, true);
            else {
                float vmax = r->measured?clamp(large*4, 20, 80):fminf(80, large/dt);
                for (int i = 0;i<2;i++)r->speed[i] = fabsf(rem[i])<(r->measured?1.5f:0.001f)?0:rem[i]/large*vmax;
            }
        }
    }
    else if (now-r->last_move>5000&&(r->speed[0]||r->speed[1]))finish_motion(r, false);
    float mv[2] = {dl/dt, dr/dt};
    for (int i = 0;i<2;i++) {
        float v = r->speed[i];
        if (fabsf(v)<0.01f) {
            r->duty[i] = r->integral[i] = 0;
            r->stall_since[i] = 0;
            continue;
        }
        if (r->measured) {
            float error = v-mv[i];
            r->integral[i] = clamp(r->integral[i]+error*dt, -80, 80);
            r->duty[i] = clamp(v/120+0.007f*error+0.003f*r->integral[i], -0.8f, 0.8f);
            if (fabsf(v)>20&&fabsf(mv[i])<2) {
                if (!r->stall_since[i])r->stall_since[i] = now;
                if (now-r->stall_since[i]>800) {
                    stall(r, i, 3);
                    break;
                }
            }
            else r->stall_since[i] = 0;
        }
        else r->duty[i] = clamp(v/150, -0.6f, 0.6f);
    }
    if (s->range_ok&&s->range_mm<100&&r->speed[0]+r->speed[1]>0)finish_motion(r, true);
    r->hal.motors(r->duty[0], r->duty[1]);
    if (r->pen_busy&&(int32_t)(now-r->pen_end)>=0)finish_pen(r, true);
    if (r->sound) {
        if ((int32_t)(now-r->sound_end)>=0) {
            finish_sound(r, true);
            if (r->pending_sweep) {
                r->pending_sweep = false;
                start_audio(r, &r->sweep_req);
            }
        }
        else {
            float t = (float)(now-r->sound_start), u = t/r->sound_duration;
            float f = r->f0+((float)r->f1-r->f0)*u;
            float vol = r->volume;
            if (r->attack&&t<r->attack)vol*=t/r->attack;
            if (r->release&&r->sound_duration-t<r->release)vol*=(r->sound_duration-t)/r->release;
            if (r->mod==1)vol*=0.5f+0.5f*sinf(2*PI*r->modrate*t/1000);
            if (r->mod==3)f*=1+0.1f*sinf(2*PI*r->modrate*t/1000);
            r->hal.tone(f<20||f>10000?0:(unsigned)f, (unsigned)clamp(vol, 0, 255));
        }
    }
}
