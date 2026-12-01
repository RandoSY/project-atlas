#include <avr/io.h>
#include <util/delay.h>
#include "serial_engine.hpp"
// PB3 / DIP pin 2, idle-high software UART, nominal 9600 baud, 8N1.
// F_CPU must match the actual configured clock (8 MHz here).
static void tx_bit(bool bit) {
    if (bit) PORTB |= _BV(PB3); else PORTB &= ~_BV(PB3);
    _delay_us(103);
}
static void tx(char c) {
    tx_bit(false);
    for (uint8_t i=0;i<8;++i) tx_bit((uint8_t(c)>>i)&1);
    tx_bit(true);
}
int main() {
    PORTB |= _BV(PB3); DDRB |= _BV(PB3);
    _delay_ms(100);
    static uint8_t a[65]={}, b[65]={};
    a[32]=1;
    uint8_t *current=a,*next=b;
    for(uint8_t t=0;t<32;++t) {
        for(uint8_t i=0;i<65;++i) tx(current[i]?'#':'.');
        tx('\r');tx('\n');
        if(t==31) break;
        step(current,next,65,30);
        uint8_t* tmp=current; current=next;next=tmp;
    }
    for(;;) {}
}
