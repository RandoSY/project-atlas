/* Independent behavioral implementation from Cytron's public TypeScript API.
* Legacy register encodings are evidence; timing, thresholds and the extension
* are ATLAS design decisions. No original PIC machine code was examined.
*/
#include "motion.h"
#include <string.h>
#include <limits.h>
static int16_t clamp(int32_t n,int16_t lim) {
    return n>lim?lim:n<-(int32_t)lim?-lim:(int16_t)n;
}
static int16_t decode16(uint8_t lo,uint8_t hi) {
    uint16_t u=(uint16_t)lo|((uint16_t)hi<<8);
    return u<=32767u?(int16_t)u:(int16_t)(-(int32_t)(65536UL-u));
}
/* Delta uses modular arithmetic, including counter rollover. Saturation catches
* an impossible jump without undefined signed overflow. */
static int16_t delta32(uint32_t n,uint32_t p) {
    uint32_t d=n-p;
    if(d<=32767u)return (int16_t)d;
    if(d>=0xffff8000UL)return (int16_t)(-(int32_t)(0UL-d));
    return d<0x80000000UL?32767:-32768;
}
static void stop(om_t *m) {
    m->drive[0]=m->drive[1]=0;
    m->integral[0]=m->integral[1]=0;
}
static void clear_commands(om_t *m) {
    uint8_t i;
    for(i=1;i<=8;i++)m->legacy[i]=0;
    memset(m->staged,0,4);
    m->target[0]=m->target[1]=0;
    m->pending_mode=0;
    m->mode=0;
    stop(m);
}
void om_trip(om_t *m,uint8_t fault) {
    m->fault|=fault;
    clear_commands(m);
}
void om_init(om_t *m,uint8_t a,uint8_t b) {
    memset(m,0,sizeof(*m));
    m->legacy[0]=OM_REV;
    m->ab[0]=a&3;
    m->ab[1]=b&3;
    m->gains[0]=m->gains[2]=16;
    /* 1.0 */
    m->watchdog=25;
    /* 500 ms */
    m->expect_index=1;
}
/* Actual power flags come from the board adapter. Threshold bytes are retained
* for interoperability but do not override physical protection in this core. */
void om_power(om_t *m,uint8_t vin,uint8_t on,uint8_t low,uint8_t over) {
    m->legacy[12]=vin;
    m->legacy[13]=!!on;
    m->legacy[14]=!!low;
    m->legacy[15]=!!over;
    m->ready=on&&!low&&!over;
    if(!m->ready)om_trip(m,OM_FAULT_POWER);
}
/* Gray-code lookup. Both-bit changes are invalid (missed edge/noise), never
* interpreted as direction. Unsigned count arithmetic wraps by definition. */
void om_encoder(om_t *m,uint8_t w,uint8_t ab) {
    static const int8_t step[16]= {
        0,1,-1,0,-1,0,0,1,1,0,0,-1,0,-1,1,0
    };
    uint8_t old;
    if(w>1)return;
    ab&=3;
    old=m->ab[w];
    m->ab[w]=ab;
    if(!m->enc_enabled)return;
    if((old^ab)==3) {
        if(m->bad[w]!=255)m->bad[w]++;
        if(m->bad[w]>=3&&m->mode==OM_MODE_VELOCITY)om_trip(m,OM_FAULT_ENCODER);
        return;
    }
    m->count[w]+=(uint32_t)(int32_t)step[(old<<2)|ab];
}
static void snapshot(om_t *m) {
    uint8_t w;
    for(w=0;w<2;w++) {
        m->snapshot_count[w]=m->count[w];
        m->snapshot_velocity[w]=m->velocity[w];
    }
    m->snapshot_status=(uint8_t)((m->enc_enabled?1:0)|(m->bad[0]?2:0)|(m->bad[1]?4:0));
}
static int16_t pi(om_t *m,uint8_t w) {
    int32_t e=(int32_t)m->target[w]-m->velocity[w];
    int32_t p=e*m->gains[w*2]/16;
    int32_t inc=e*m->gains[w*2+1]/16;
    int16_t next=clamp((int32_t)m->integral[w]+inc,255);
    int32_t u=p+next;
    /* Conditional integration avoids winding up at output limits. */
    if((u<=255&&u>=-255)||(u>255&&inc<0)||(u< -255&&inc>0))m->integral[w]=next;
    return clamp(p+m->integral[w],255);
}
void om_tick20(om_t *m) {
    uint8_t w;
    for(w=0;w<2;w++) {
        m->velocity[w]=delta32(m->count[w],m->previous[w]);
        m->previous[w]=m->count[w];
    }
    if(!m->ready||m->fault) {
        stop(m);
        return;
    }
    if(m->mode==0) {
        stop(m);
        return;
    }
    if(m->age<255)m->age++;
    /* Extension velocity always requires a live command lease. Legacy open loop is intentionally lease-protected as a safety deviation. */
    if(m->age>=m->watchdog) {
        om_trip(m,OM_FAULT_WATCHDOG);
        return;
    }
    for(w=0;w<2;w++) {
        int16_t u=0;
        if(m->mode==OM_MODE_OPEN) {
            uint8_t a=m->legacy[5+w*2],b=m->legacy[6+w*2];
            /* Both nonzero is a transient during a legacy reversal: stop rather than drive both. */
            if(a&&b)u=0;
            else u=(int16_t)a-b;
        }
        else if(m->mode==OM_MODE_VELOCITY&&m->enc_enabled) {
            if(m->target[w])u=pi(m,w);
            else m->integral[w]=0;
            /* 500 ms sustained target with no encoder progress: conservative fault. */
            if(m->target[w]&&m->velocity[w]==0) {
                if(++m->stall[w]>=25) {
                    om_trip(m,OM_FAULT_STALL);
                    return;
                }
            }
            else m->stall[w]=0;
        }
        /* Insert one control interval of zero output on a reversal. Board HAL must independently guarantee safe bridge switching. */
        if((m->drive[w]>0&&u<0)||(m->drive[w]<0&&u>0))u=0;
        m->drive[w]=u;
    }
}
void om_write(om_t *m,uint8_t r,uint8_t d) {
    if(r>=1&&r<=4) {
        if(d&& (d<50||d>250)) {
            om_trip(m,OM_FAULT_COMMAND);
            return;
        }
        if(m->ready&&!m->fault)m->legacy[r]=d;
        return;
    }
    if(r>=5&&r<=8) {
        if(m->ready&&!m->fault&&m->mode!=OM_MODE_VELOCITY) {
            m->legacy[r]=d;
            m->mode=OM_MODE_OPEN;
            m->age=0;
        }
        return;
    }
    if(r>=9&&r<=11) {
        m->legacy[r]=d;
        return;
    }
    switch(r) {
        case 0x12:
        /* 1 enable, 2 disable, 4 reset (idle only). */
        if(m->mode!=0)break;
        if(d&2)m->enc_enabled=0;
        if(d&1)m->enc_enabled=1;
        if(d&4) {
            memset(m->count,0,sizeof m->count);
            memset(m->previous,0,sizeof m->previous);
            memset(m->velocity,0,sizeof m->velocity);
            memset(m->bad,0,2);
            memset(m->stall,0,2);
            snapshot(m);
        }
        break;
        case 0x20:case 0x21:case 0x22:case 0x23:m->staged[r-0x20]=d;
        break;
        case 0x24:case 0x25:case 0x26:case 0x27:if(!m->mode)m->gains[r-0x24]=d;
        break;
        case 0x28:if(d<=2)m->pending_mode=d;
        else om_trip(m,OM_FAULT_COMMAND);
        break;
        case 0x29:
        /* Explicit reset of latched faults; never re-enables drive. */
        if(d==0xC3&&m->ready&&!m->mode) {
            m->fault=0;
            m->age=0;
            memset(m->bad,0,2);
            memset(m->stall,0,2);
        }
        break;
        case 0x2A:if(d>=5&&d<=100&&!m->mode)m->watchdog=d;
        else if(d==0)m->age=0;
        break;
        case 0x2B:if(d==1)snapshot(m);
        else if(d==2) {
            if(!m->ready||m->fault)break;
            if(m->pending_mode==2&&!m->enc_enabled) {
                om_trip(m,OM_FAULT_COMMAND);
                break;
            }
            if(m->mode!=m->pending_mode) {
                stop(m);
                memset(m->stall,0,2);
                memset(m->legacy+5,0,4);
            }
            m->target[0]=decode16(m->staged[0],m->staged[1]);
            m->target[1]=decode16(m->staged[2],m->staged[3]);
            m->mode=m->pending_mode;
            m->age=0;
            if(!m->mode)clear_commands(m);
        }
        else if(d==0xE0)clear_commands(m);
        break;
        default:break;
    }
}
uint8_t om_read(const om_t *m,uint8_t r) {
    if(r<16)return m->legacy[r];
    if(r>=0x14&&r<=0x1B)return (uint8_t)(m->snapshot_count[(r-0x14)/4]>>(8*((r-0x14)%4)));
    if(r>=0x1C&&r<=0x1F)return (uint8_t)((uint16_t)m->snapshot_velocity[(r-0x1C)/2]>>(8*((r-0x1C)%2)));
    if(r>=0x20&&r<=0x23)return m->staged[r-0x20];
    if(r>=0x24&&r<=0x27)return m->gains[r-0x24];
    switch(r) {
        case 0x10:return OM_ID;
        case 0x11:return 0x0F;
        case 0x12:return m->enc_enabled;
        case 0x13:return m->snapshot_status;
        case 0x28:return m->mode;
        case 0x29:return m->fault;
        case 0x2A:return m->watchdog;
        case 0x2B:return 0;
        default:return 0;
    }
}
/* Start a write transaction: first data byte selects register; following bytes
* auto-increment. Repeated-start read retains the pointer. Wrap is explicit. */
void om_rx_start(om_t *m) {
    m->expect_index=1;
}
void om_rx_byte(om_t *m,uint8_t b) {
    if(m->expect_index) {
        m->ptr=b;
        m->expect_index=0;
    }
    else {
        om_write(m,m->ptr,b);
        m->ptr++;
    }
}
uint8_t om_tx_byte(om_t *m) {
    uint8_t b=om_read(m,m->ptr);
    m->ptr++;
    return b;
}
/* Servo encoding from MakeCode: 50..250. 10 us/step is a proposed timing
* interpretation (500..2500 us); actual waveform must be measured. */
uint16_t om_servo_us(const om_t *m,uint8_t ch) {
    return ch<4&&m->ready&&!m->fault?(uint16_t)m->legacy[ch+1]*10u:0;
}
