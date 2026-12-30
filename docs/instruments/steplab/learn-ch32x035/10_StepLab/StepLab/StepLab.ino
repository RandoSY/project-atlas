#include <initializer_list>
// Project ATLAS | StepLab 0.3 | Revision B socket carrier
// Set DISPLAY_ON to 0 for no U8g2 dependency.
#define DISPLAY_ON 1
#define SAVE_FLASH 1
#include <Arduino.h>
#include <Wire.h>
#include <math.h>
#include <string.h>
#include <stdio.h>
#if DISPLAY_ON
#include <U8x8lib.h>
U8X8_SSD1306_128X64_NONAME_HW_I2C oled(U8X8_PIN_NONE);
#endif
#include "Walk.h"
#include "Carrier.h"
uint8_t sensor=0;
bool durable=false;
bool screen=false,beeps=true,streaming=false;
Walk walk;
Report last;
uint32_t tick,chirpStart,chirpLength,displayTime,downAt,changed,firstTap;
bool rawDown,down,pending,handled;
int knob,level,gravity;
char cmd[32];
byte pos;
bool getBytes(int addr,int reg,byte *b,int n,bool wide=false){
 Wire.beginTransmission(addr);
 if(wide) Wire.write((byte)(reg>>8));
 Wire.write((byte)reg);
 if(Wire.endTransmission(false)!=0 || Wire.requestFrom((uint8_t)addr,(uint8_t)n)!=n)return false;
 while(n--)*b++=Wire.read();
 return true;
}
bool putReg(byte reg,byte v){
 Wire.beginTransmission(sensor);Wire.write(reg);Wire.write(v);return Wire.endTransmission()==0;
}
bool probe(int a){Wire.beginTransmission(a);return Wire.endTransmission()==0;}
bool initSensor(){
 for(int a: {0x53,0x1D}){
  byte id;
  if(getBytes(a,0,&id,1)&&id==0xe5){
   sensor=a;
   if(putReg(0x2d,0)&&putReg(0x31,9)&&putReg(0x2c,9)&&putReg(0x2d,8))return true;
  }
 }
 sensor=0;return false;
}
#if SAVE_FLASH
#ifdef ARDUINO_ARCH_ESP32
#include "EspStore.h"
#else
#include "Journal.h"
#endif
#endif
void chirp(int duration){
 chirpStart=millis();chirpLength=duration;
 digitalWrite(buzzPin,beeps?HIGH:LOW);
}
void printPart(const char *tag,uint32_t id,int i,const Stats &s){
 Serial.print(tag);Serial.print(',');Serial.print(id);Serial.print(',');Serial.print(i);
 for(auto v: {s.ms,s.steps,s.adc,s.mg,s.steps?s.sum/s.steps:0u,s.high,s.low,s.close,s.errors,s.gaps}){
  Serial.print(',');Serial.print(v);
 }
 Serial.println();
}
void report(const Report &r){
 if(!r.id){Serial.println("EMPTY");return;}
 printPart("REPORT",r.id,0,r.total);
 for(unsigned i=0;i<r.used;i++) printPart("LAP",r.id,i+1,r.laps[i]);
 Serial.print("RANGE,");Serial.print(r.minLevel);Serial.print(',');Serial.println(r.maxLevel);
 Serial.print("SWEEP");for(auto v:r.sweep){Serial.print(',');Serial.print(v);}Serial.println();
 Serial.print("INITIAL,");Serial.println(r.initial);
}
void beginWalk(bool timed){
 if(walk.active||!sensor){Serial.println("ERR,Check sensor or active trial");return;}
 pending=false;walk.start(millis(),knob,timed);Serial.println(timed?"COUNTDOWN":"START");chirp(80);
}
void finishWalk(){
 if(!walk.active)return;
 pending=false;
 if(walk.waiting){walk.active=false;walk.waiting=false;Serial.println("CANCEL");return;}
 walk.stop(millis(),knob,level,last);chirp(260);
#if SAVE_FLASH
 durable=saveSlot(); Serial.println(durable?"SAVED":"ERR,flash failed - RAM only");
#else
 durable=false;Serial.println("RAM ONLY");
#endif
 Serial.println("STOP");report(last);
}
void markLap(){
 if(walk.active&&!walk.waiting&&walk.split(millis(),knob,level)){
  printPart("MARK",last.id+1,walk.count,walk.parts[walk.count-1]);chirp(120);
 }else Serial.println("ERR,No walk or split limit");
}
void command(){
 if(!strcmp(cmd,"DEVICE")){
  Serial.print("DEVICE,B," MODULE_ID ",0.3,");Serial.print(nativeReading);
  Serial.print(',');Serial.print(knobMin);Serial.print(',');Serial.println(knobMax);return;
 }
 if(!strcmp(cmd,"MINIMUM")||!strcmp(cmd,"MAXIMUM")){
  if(walk.active){Serial.println("ERR,Stop before calibration");return;}
  bool low=!strcmp(cmd,"MINIMUM");
  if(low && nativeReading<500)knobMin=nativeReading;
  else if(!low && nativeReading>1400 && nativeReading<=4095)knobMax=nativeReading;
  else {Serial.println("ERR,Turn knob to requested end");return;}
  Serial.println("OK,Endpoint stored until power off");return;
 }
 if(!strcmp(cmd,"START"))beginWalk(false);
 else if(!strcmp(cmd,"6MIN"))beginWalk(true);
 else if(!strcmp(cmd,"STOP"))finishWalk();
 else if(!strcmp(cmd,"MARK"))markLap();
 else if(!strcmp(cmd,"REPORT"))report(last);
 else if(!strcmp(cmd,"HISTORY")){
#if SAVE_FLASH
 if(walk.active){Serial.println("ERR,Stop before history");return;}
 Report r;bool found=false;for(int i=0;i<8;i++)if(readSlot(i,r)){report(r);found=true;}if(!found)Serial.println("EMPTY");
#else
 report(last);
#endif
 }
 else if(!strcmp(cmd,"STREAM ON"))streaming=true;
 else if(!strcmp(cmd,"STREAM OFF"))streaming=false;
 else if(!strcmp(cmd,"BEEP ON"))beeps=true;
 else if(!strcmp(cmd,"BEEP OFF"))beeps=false;
 else if(!strcmp(cmd,"STATUS")||!strcmp(cmd,"CAL")){
 Serial.print(sensor?(walk.waiting?"COUNTDOWN":walk.active?"START":"IDLE"):"ERR,ADXL345 missing");
 Serial.print(',');Serial.print(knob);Serial.print(',');Serial.println(level);
 }else Serial.println("DEVICE MINIMUM MAXIMUM START STOP MARK 6MIN REPORT HISTORY STATUS CAL STREAM ON/OFF BEEP ON/OFF");
}
void buttons(uint32_t now){
 bool state=digitalRead(buttonPin)==LOW;
 if(state!=rawDown){rawDown=state;changed=now;}
 if(now-changed>=25&&down!=state){
  down=state;
  if(down){downAt=now;handled=false;}
  else if(!handled){
   if(!walk.active)beginWalk(false);
   else if(pending){pending=false;markLap();}
   else {pending=true;firstTap=now;}
  }
 }
 if(down&&!handled&&now-downAt>=1200){
  handled=true;pending=false;
  if(walk.active)finishWalk();else beginWalk(true);
 }
 if(pending&&!down&&now-firstTap>350)finishWalk();
}
int axis(byte*p){return (int16_t)(p[0]|(uint16_t(p[1])<<8));}
void sample(uint32_t now){
 knob=(knob*3+readKnob()+2)/4;
 level=400-(knob*380L+2047)/4095;
 byte b[6];
 if(!sensor||!getBytes(sensor,0x32,b,6)){
  walk.fault(); Serial.println("ERR,ADXL345 read");return;
 }
 int x=axis(b),y=axis(b+2),z=axis(b+4);
 int a=int(sqrtf(float(x*x+y*y+z*z))*3.90625f+0.5f);
 if(!gravity)gravity=a*64;
 gravity+=a-gravity/64;
 int motion=a-gravity/64;
 bool hit=walk.observe(now,motion,level);
 if(hit&&(!chirpLength||chirpLength<=40))chirp(40);
 if(streaming&&Serial){
  Serial.print("S");
  for(long v:{long(now),long(x),long(y),long(z),long(motion),long(knob),long(level),long(hit),long(walk.total.steps),long(walk.elapsed(now)),long(walk.active&&!walk.waiting)}){
   Serial.print(',');Serial.print(v);
  }
  Serial.println();
 }
}
void draw(uint32_t now){
#if DISPLAY_ON
 if(!screen||now-displayTime<120)return;
 displayTime=now;
 static int row=0;char s[24];
 bool run=walk.active;
 Stats &t=run?walk.total:last.total;
 unsigned long ms=run?walk.elapsed(now):t.ms;
 switch(row){
 case 0: snprintf(s,sizeof s,"%-16s",!sensor?"SENSOR ERROR":walk.waiting?"GET READY":run?"RECORDING":last.id?(durable?"SAVED":"RAM ONLY"):"CALIBRATE");break;
 case 1: snprintf(s,sizeof s,"%6lu steps    ",(unsigned long)t.steps);break;
 case 2: snprintf(s,sizeof s,"%6lu step/min ",ms?t.steps*60000UL/ms:0UL);break;
 case 3: snprintf(s,sizeof s,"%5lu:%02lu elapsed",ms/60000,ms/1000%60);break;
 case 4: snprintf(s,sizeof s,"Knob  %3d mg    ",level);break;
 case 5: snprintf(s,sizeof s,"Final %3lu mg    ",(unsigned long)last.total.mg);break;
 case 6: snprintf(s,sizeof s,"Splits %2u       ",unsigned(run?walk.count:last.used));break;
 default: snprintf(s,sizeof s,"%-16s",walk.bad?"CHECK SENSOR":run?"Tap to stop":"Tap to start");
 }
 s[16]=0;oled.drawString(0,row,s);row=(row+1)%8;
#endif
}
void setup(){
 pinMode(buttonPin,INPUT_PULLUP);pinMode(buzzPin,OUTPUT);digitalWrite(buzzPin,LOW);
 Serial.begin(115200);analogReadResolution(12);
#ifdef ARDUINO_ARCH_ESP32
 analogSetPinAttenuation(knobPin,ADC_11db);
#endif
 knob=readKnob();level=400-(knob*380L+2047)/4095;
 Wire.begin();
#if DISPLAY_ON
 screen=probe(0x3c);
 if(screen){oled.begin();oled.setFont(u8x8_font_chroma48medium8_r);oled.clearDisplay();}
#endif
#if SAVE_FLASH
 Report r;for(int i=0;i<8;i++)if(readSlot(i,r)&&r.id>last.id){last=r;durable=true;}
#endif
 initSensor();tick=millis();
}
void loop(){
 while(Serial.available()){
  char ch=Serial.read();
  if(ch=='\n'||ch=='\r'){if(pos){cmd[pos]=0;command();pos=0;}}
  else if(pos<sizeof(cmd)-1)cmd[pos++]=ch;
 }
 uint32_t now=millis();
 buttons(now);now=millis();
 if(chirpLength&&now-chirpStart>=chirpLength){digitalWrite(buzzPin,LOW);chirpLength=0;}
 if(walk.waiting&&now-walk.origin>=5000){walk.waiting=false;walk.origin=walk.boundary=now;Serial.println("START");chirp(150);}
 if(walk.active&&walk.timed&&walk.elapsed(now)>=360000){finishWalk();return;}
 if(now-tick>=20){
  if(now-tick>=40)walk.gap((now-tick)/20-1);
  tick+=((now-tick)/20)*20;
  if(sensor)sample(now);
 }
 draw(now);
}
