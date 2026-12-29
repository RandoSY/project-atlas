#pragma once
// Rev B only. D1 = pot wiper, D7 = active low key, D3 = buzzer driver.
// 3V3 -- 6.2k -- 10k linear pot -- 1k -- GND
#if defined(ARDUINO_XIAO_ESP32C3)
static_assert(D1==3 && D3==5 && D4==6 && D5==7 && D7==20,"C3 variant mismatch");
#define MODULE_ID "ESP32C3"
#elif defined(ARDUINO_XIAO_ESP32S3)
static_assert(D1==2 && D3==4 && D4==5 && D5==6 && D7==44,"S3 variant mismatch");
#define MODULE_ID "ESP32S3"
#elif defined(ARDUINO_XIAO_CH32X035) || defined(MOCK_FLASH)
#define MODULE_ID "CH32X035"
#else
#error Select Seeed XIAO CH32X035, XIAO_ESP32C3 or XIAO_ESP32S3.
#endif
#if defined(ARDUINO_ARCH_ESP32) && !ARDUINO_USB_CDC_ON_BOOT
#error Enable USB CDC On Boot. D7 is reserved for the pushbutton.
#endif
const int buttonPin=D7,buzzPin=D3,knobPin=D1;
int nativeReading;
#ifdef ARDUINO_ARCH_ESP32
// Millivolts, with chip calibration where supported.
const int defaultMin=192,defaultMax=2110;
#else
// Counts, with ADC reference tracking the supply.
const int defaultMin=238,defaultMax=2619;
#endif
int knobMin=defaultMin,knobMax=defaultMax;
inline int normalized(int v){
 if(v<=knobMin)return 0;
 if(v>=knobMax)return 4095;
 long span=knobMax-knobMin;
 return ((v-knobMin)*4095L+span/2)/span;
}
inline int readKnob(){
#ifdef ARDUINO_ARCH_ESP32
 nativeReading=analogReadMilliVolts(knobPin);
#else
 nativeReading=analogRead(knobPin);
#endif
 return normalized(nativeReading);
}
