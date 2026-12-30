// StepLab GY-291 3.3 V screen v1.0. See README before applying power.
#include <Arduino.h>
#include <Wire.h>
static uint8_t addr;
static uint8_t faces;
static bool ready;
static unsigned long samples;
static const char *fault;
static bool failTest(const char *why) { fault=why; return false; }

static bool getRegs(uint8_t reg,uint8_t *buf,uint8_t count) {
  Wire.beginTransmission(addr);
  Wire.write(reg);
  if(Wire.endTransmission(false)!=0) return failTest("register select / NACK");
  if(Wire.requestFrom(addr,count)!=count) return failTest("short read");
  for(uint8_t i=0;i<count;i++) {
    int v=Wire.read();
    if(v<0) return failTest("read buffer empty");
    buf[i]=(uint8_t)v;
  }
  return true;
}
static bool checkReg(uint8_t reg,uint8_t expect) {
  uint8_t v;
  if(!getRegs(reg,&v,1)) return false;
  if(v==expect) return true;
  Serial.print("Register,expected,actual (decimal) ");
  Serial.print(reg); Serial.print(','); Serial.print(expect); Serial.print(','); Serial.println(v);
  return failTest("ID or configuration mismatch");
}
static bool configOK() {
  return checkReg(0,0xE5)&&checkReg(0x2D,8)&&checkReg(0x31,8)
      &&checkReg(0x2C,10)&&checkReg(0x38,0);
}
static bool putReg(uint8_t reg,uint8_t value) {
  Wire.beginTransmission(addr); Wire.write(reg); Wire.write(value);
  if(Wire.endTransmission()!=0) return failTest("write failed");
  return checkReg(reg,value);
}
static bool startSensor() {
  uint8_t found=0;
  for(uint8_t a=0x53;;a=0x1D) {
    Wire.beginTransmission(a);
    if(Wire.endTransmission()==0) {addr=a; found++;}
    if(a==0x1D) break;
  }
  if(found!=1) return failTest("need exactly one ACK at 0x53 or 0x1D");
  Serial.println(addr==0x53?"Address 0x53":"Address 0x1D");
  if(!checkReg(0,0xE5)||!putReg(0x2D,0)||!putReg(0x38,0)||
     !putReg(0x31,8)||!putReg(0x2C,10)||!putReg(0x2D,8)) return false;
  delay(50);
  return configOK();
}
static bool fresh(int *xyz) {
  uint8_t b[6];
  uint32_t t=millis();
  for(;;) {
    if(!getRegs(0x30,b,1)) return false;
    if((uint32_t)(millis()-t)>=50) return failTest("DATA_READY timeout");
    if(b[0]&128) break;
    delay(1);
  }
  if(!getRegs(0x32,b,6)) return false;
  for(int k=0;k<3;k++) xyz[k]=(int16_t)(b[2*k]|((uint16_t)b[2*k+1]<<8));
  ++samples;
  return true;
}
static void promptFace() {
  Serial.print("Captured ");
  for(int k=0;k<6;k++) if(faces&(1<<k)) {
    Serial.print(k%2?'-':'+'); Serial.print("XYZ"[k/2]); Serial.print(' ');
  }
  Serial.println(" / Hold a new face still. Send F.");
}
static bool captureFace() {
  int x[3],lo[3]={32767,32767,32767},hi[3]={-32768,-32768,-32768};
  long sum[3]={0,0,0};
  delay(500);
  if(!fresh(x)) return false; // discard previously latched data
  for(int i=0;i<100;i++) {
    if(!fresh(x)) return false;
    for(int k=0;k<3;k++) {
      sum[k]+=x[k];
      if(x[k]<lo[k]) lo[k]=x[k];
      if(x[k]>hi[k]) hi[k]=x[k];
    }
  }
  int face=-1;
  bool stable=true;
  Serial.print("Mean XYZ (counts) ");
  for(int k=0;k<3;k++) {
    long mean=sum[k]/100;
    Serial.print(mean); Serial.print(' ');
    long a=mean<0?-mean:mean;
    if(hi[k]-lo[k]>40) stable=false;
    if(a>=205 && a<=307 && face<0) face=2*k+(mean<0);
    else if(a>64) stable=false;
  }
  if(!stable||face<0) Serial.println("RETRY: tilt, movement or offset");
  else if(faces&(1<<face)) Serial.println("Duplicate face");
  else { faces|=1<<face; Serial.println("Accepted"); }
  return configOK();
}
static bool soak() {
  Serial.println("Keep still for 5 minutes. Progress every 30 seconds.");
  uint32_t t=millis(),next=30000,elapsed=0;
  int x[3],prev[3]={0,0,0};
  unsigned long n=0,bad=0,repeat=0;
  while(elapsed<300000UL) {
    if(!fresh(x)) return false;
    long norm=0; bool same=true;
    for(int k=0;k<3;k++) {
      if(x[k]<-512||x[k]>511) return failTest("invalid 10-bit sample");
      norm+=(long)x[k]*x[k];
      if(x[k]!=prev[k]) same=false;
      prev[k]=x[k];
    }
    if(norm<205L*205||norm>307L*307) ++bad;
    repeat=same?repeat+1:0;
    if(repeat>=200) return failTest("unchanged XYZ for 200 updates");
    if(++n%100==0 && !configOK()) return false;
    elapsed=(uint32_t)(millis()-t);
    if(elapsed>=next) {
      Serial.print("ms,samples,outside "); Serial.print(elapsed); Serial.print(',');
      Serial.print(n); Serial.print(','); Serial.println(bad); next+=30000;
    }
  }
  if(n<27000||n>33000) return failTest("observed sample rate outside 90-110 Hz");
  if(bad) return failTest("stationary magnitude outside screen");
  return configOK();
}
static void reportFault() {
  ready=false;
  Serial.print("FAIL at total sample "); Serial.print(samples); Serial.print(" - ");
  Serial.println(fault); Serial.println("Record failure. Power cycle before retest.");
}
void setup() {
  Serial.begin(115200);
  delay(300);
#if defined(ARDUINO_ARCH_ESP32)
  Wire.begin(SDA,SCL);
#else
  Wire.begin();
#endif
  Wire.setClock(100000);
  ready=startSensor();
}
void loop() {
  if(!Serial.available()) {delay(5);return;}
  int cmd=Serial.read();
  if(cmd<=32) return;
  if(!ready) {reportFault();return;}
  if(faces==63) {Serial.println("DIGITAL PASS. Check meter log separately.");return;}
  if(cmd=='f'||cmd=='F') {
    if(!captureFace()) {reportFault();return;}
    if(faces==63) {
      if(!soak()) {reportFault();return;}
      Serial.println("DIGITAL PASS. Check meter log separately.");return;
    }
  } else {
    if(!configOK()) {reportFault();return;}
    Serial.println(addr==0x53?"BOOT OK 0x53 ID E5":"BOOT OK 0x1D ID E5");
  }
  promptFace();
}
