// Project Atlas: Tiny to Titan — Digispark ATtiny85, physical target.
// Arduino IDE or standalone AVR C++; no runtime USB or Arduino Serial.
// Build for the actual CPU clock. P0/PB0 = TX, 9600 baud 8N1.
#pragma once
#include <stdint.h>
#ifdef __CUDACC__
#define BOTH __host__ __device__
#else
#define BOTH
#endif
// Inputs must be 0 or 1. All architectures use this exact function.
BOTH inline uint8_t next_cell(uint8_t l, uint8_t c, uint8_t r, uint8_t rule) {
    return (rule >> ((l << 2) | (c << 1) | r)) & 1u;
}

#if defined(HOST_TEST)
#include <stdio.h>
static void tx(char c) { putchar(c); }
#else
#include <avr/io.h>
#include <avr/interrupt.h>
#include <util/delay.h>
static inline void tx_bit(bool bit) {
    if (bit) PORTB |= _BV(PB0); else PORTB &= ~_BV(PB0);
    _delay_us(103);
}
static void tx(char c) {
    uint8_t saved = SREG;
    cli();
    tx_bit(false);
    for (uint8_t i=0;i<8;++i) tx_bit((uint8_t(c)>>i)&1u);
    tx_bit(true);
    SREG = saved;
}
#endif
static uint8_t a[65], b[65];
static void emit_pattern() {
    for (uint8_t i=0;i<65;++i) a[i]=b[i]=0;
    a[32]=1;
    uint8_t *current=a,*next=b;
    for (uint8_t t=0;t<32;++t) {
        for (uint8_t i=0;i<65;++i) tx(current[i]?'#':'.');
        tx('\r'); tx('\n');
        if(t==31) break;
        for(uint8_t i=0;i<65;++i)
            next[i]=next_cell(i?current[i-1]:0,current[i],i<64?current[i+1]:0,30);
        uint8_t *tmp=current; current=next; next=tmp;
    }
}
#if defined(HOST_TEST)
int main() { emit_pattern(); }
#else
void setup() {
    PORTB |= _BV(PB0); DDRB |= _BV(PB0);
    _delay_ms(1000);
    emit_pattern();
}
void loop() {}
#ifndef ARDUINO
int main() { setup(); for(;;) loop(); }
#endif
#endif
