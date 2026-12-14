#include "motion.h"
#include <assert.h>
#include <stdio.h>
static void wr(om_t*m,uint8_t r,uint8_t d) {
    om_rx_start(m);
    om_rx_byte(m,r);
    om_rx_byte(m,d);
}
static uint8_t rd(om_t*m,uint8_t r) {
    om_rx_start(m);
    om_rx_byte(m,r);
    return om_tx_byte(m);
}
static void power(om_t*m) {
    om_init(m,0,0);
    om_power(m,55,1,0,0);
}
static void cycle(om_t*m,int w) {
    om_encoder(m,w,1);
    om_encoder(m,w,3);
    om_encoder(m,w,2);
    om_encoder(m,w,0);
}
int main(void) {
    om_t m;
    int i;
    power(&m);
    assert(rd(&m,12)==55&&rd(&m,13)==1);
    assert(rd(&m,0)==OM_REV);
    wr(&m,1,150);
    assert(om_servo_us(&m,0)==1500);
    wr(&m,1,0);
    assert(!om_servo_us(&m,0));
    wr(&m,5,120);
    om_tick20(&m);
    assert(m.drive[0]==120);
    wr(&m,6,90);
    om_tick20(&m);
    assert(!m.drive[0]);
    wr(&m,5,0);
    om_tick20(&m);
    assert(m.drive[0]==-90);
    for(i=0;i<25;i++)om_tick20(&m);
    assert(m.fault&OM_FAULT_WATCHDOG);
    assert(!m.drive[0]);
    wr(&m,0x29,0xC3);
    assert(!m.fault&&!m.mode);
    wr(&m,0x12,5);
    cycle(&m,0);
    assert(m.count[0]==4);
    om_encoder(&m,1,2);
    om_encoder(&m,1,3);
    om_encoder(&m,1,1);
    om_encoder(&m,1,0);
    assert(m.count[1]==0xfffffffcUL);
    om_tick20(&m);
    assert(m.velocity[0]==4&&m.velocity[1]==-4);
    wr(&m,0x2B,1);
    cycle(&m,0);
    assert(rd(&m,0x14)==4);
    assert(rd(&m,0x18)==252);
    wr(&m,0x20,20);
    wr(&m,0x22,20);
    wr(&m,0x28,2);
    wr(&m,0x2B,2);
    assert(m.mode==2);
    om_tick20(&m);
    assert(m.drive[0]>0&&m.drive[1]>0);
    om_power(&m,70,1,0,1);
    assert(!m.drive[0]&&!m.mode&&(m.fault&OM_FAULT_POWER));
    wr(&m,0x29,0xC3);
    assert(m.fault);
    power(&m);
    wr(&m,0x28,2);
    wr(&m,0x2B,2);
    assert(m.fault&OM_FAULT_COMMAND);
    power(&m);
    wr(&m,0x12,5);
    wr(&m,0x20,10);
    wr(&m,0x28,2);
    wr(&m,0x2B,2);
    for(i=0;i<25;i++) {
        wr(&m,0x2A,0);
        om_tick20(&m);
    }
    assert(m.fault&OM_FAULT_STALL);
    power(&m);
    wr(&m,0x12,5);
    m.count[0]=0xffffffffUL;
    m.previous[0]=0xffffffffUL;
    om_encoder(&m,0,1);
    om_tick20(&m);
    assert(m.count[0]==0&&m.velocity[0]==1);
    printf("PASS: legacy register transactions, servo encoding, reversal interlock, watchdog, fault reset, quadrature, signed rollover, atomic snapshot, PI, power and stall protection; core state %zu bytes on host\n",sizeof m);
    return 0;
}
