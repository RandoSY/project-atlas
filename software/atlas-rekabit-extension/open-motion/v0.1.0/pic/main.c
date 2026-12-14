/* PIC16F1827 reference BENCH adapter, XC8. Not a REKA:BIT board image.
 * I2C slave on default MSSP1 pins RB1 SDA/RB4 SCL; four encoder inputs
 * RB0/RB2/RB3/RB5. Confirm against device/package before wiring.
 * No motor/servo GPIO is driven. The board-specific output/power HAL must
 * be implemented after tracing the PCB and verifying the original waveforms.
 * Timer2 creates 1 ms tick; foreground performs 20 ms core update. I2C and
 * encoder events execute in ISR. The foreground disables interrupts only for
 * bounded core update; measure clock-stretch/edge losses on real silicon.
 */
#include <xc.h>
#include "../src/motion.h"
#pragma config FOSC=INTOSC, WDTE=OFF, PWRTE=ON, MCLRE=ON, CP=OFF, CPD=OFF, BOREN=ON, CLKOUTEN=OFF, IESO=OFF, FCMEN=OFF
#pragma config PLLEN=ON, LVP=OFF
static om_t state;
static volatile uint8_t ticks;
static uint8_t left(uint8_t p){return (p&1u)|((p>>1)&2u);}
static uint8_t right(uint8_t p){return ((p>>3)&1u)|((p>>4)&2u);}
static void init(void){uint8_t p;
 /* 8 MHz HFINTOSC x4 PLL = 32 MHz. All pins are inputs in this profile. */
 OSCCON=0xF0;ANSELA=0;ANSELB=0;TRISA=0xFF;TRISB=0xFF;
 APFCON0=0;APFCON1=0;LATA=0;LATB=0;
 p=PORTB;om_init(&state,left(p),right(p));
 /* Synthetic power-valid signal for isolated protocol bench ONLY. */
 om_power(&state,50,1,0,0);
 IOCBP=0x2D;IOCBN=0x2D;IOCBF=0;INTCONbits.IOCIE=1;
 /* 7-bit address mode, clock stretching enabled for slave receive. */
 SSP1STAT=0x80;SSP1ADD=(OM_ADDR<<1);SSP1MSK=0xFE;
 SSP1CON2=0x01;SSP1CON3=0;SSP1CON1=0x36;
 PIR1bits.SSP1IF=0;PIE1bits.SSP1IE=1;
 /* Fosc/4=8 MHz, prescale 16, PR2=124, postscale 4 => 1 ms. */
 PR2=124;TMR2=0;T2CON=0x1F;PIR1bits.TMR2IF=0;PIE1bits.TMR2IE=1;
 INTCONbits.PEIE=1;INTCONbits.GIE=1;
}
void __interrupt() isr(void){uint8_t p,d;
 if(INTCONbits.IOCIF){p=PORTB;IOCBF=0;om_encoder(&state,0,left(p));om_encoder(&state,1,right(p));}
 if(PIR1bits.SSP1IF){
  /* Inspect D/A and R/W before reading the buffer. A transmit ACK advances
   * the register pointer; NACK ends the transfer. Overflow/collision trips. */
  uint8_t st=SSP1STAT;PIR1bits.SSP1IF=0;
  if(SSP1CON1bits.SSPOV||SSP1CON1bits.WCOL){if(st&1)d=SSP1BUF;SSP1CON1bits.SSPOV=0;SSP1CON1bits.WCOL=0;om_trip(&state,OM_FAULT_TIMING);}
  else if(!(st&0x20)){if(st&1)d=SSP1BUF;if(st&4)SSP1BUF=om_tx_byte(&state);else om_rx_start(&state);}
  else if(!(st&4)){if(st&1){d=SSP1BUF;om_rx_byte(&state,d);}}
  else if(!SSP1CON2bits.ACKSTAT){SSP1BUF=om_tx_byte(&state);}
  SSP1CON1bits.CKP=1;
 }
 if(PIR1bits.TMR2IF){PIR1bits.TMR2IF=0;if(ticks<255)ticks++;}
}
void main(void){init();for(;;){if(ticks>=20){INTCONbits.GIE=0;if(ticks>=40){om_trip(&state,OM_FAULT_TIMING);ticks=0;}else{ticks-=20;om_tick20(&state);}INTCONbits.GIE=1;/* No actuator outputs in bench profile. */}}}
