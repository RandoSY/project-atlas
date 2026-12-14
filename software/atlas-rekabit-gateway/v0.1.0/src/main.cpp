#include <Arduino.h>
#include <AtlasRekaBit.h>
#include <stdio.h>
#include <string.h>
#if ATLAS_BLE
#include <NimBLEDevice.h>
#include <freertos/queue.h>
#endif
using namespace atlas;
RekaBit reka;
MicroBitV2 micro;
static bool ready=false, motion=false, nativeOnly=false;
static uint32_t lastReport=0, lastAct=0, lastSafety=0;
static bool active=false;
static char serialLine[80]; static size_t serialLen=0; static bool overflow=false;
#if ATLAS_BLE
static NimBLECharacteristic *tx=nullptr;
static QueueHandle_t rxQueue=nullptr;
struct Packet {char data[80];};
class RxCallbacks: public NimBLECharacteristicCallbacks {
 void onWrite(NimBLECharacteristic *c,NimBLEConnInfo &) override {
  auto v=c->getValue(); Packet p{}; size_t n=v.size();
  if(!n || n>=sizeof(p.data) || !rxQueue)return;
  memcpy(p.data,v.data(),n); xQueueSend(rxQueue,&p,0);
 }
} rxCallbacks;
class ServerCallbacks: public NimBLEServerCallbacks {
 void onDisconnect(NimBLEServer *,NimBLEConnInfo &,int) override {NimBLEDevice::startAdvertising();}
} serverCallbacks;
static void startBle(){
 rxQueue=xQueueCreate(8,sizeof(Packet)); if(!rxQueue){Serial.println("BLE queue allocation failed");return;}
 NimBLEDevice::init("ATLAS-REKA"); auto *server=NimBLEDevice::createServer();server->setCallbacks(&serverCallbacks);
 auto *svc=server->createService("6e400001-b5a3-f393-e0a9-e50e24dcca9e");
 auto *rx=svc->createCharacteristic("6e400002-b5a3-f393-e0a9-e50e24dcca9e",NIMBLE_PROPERTY::WRITE|NIMBLE_PROPERTY::WRITE_NR,79);
 tx=svc->createCharacteristic("6e400003-b5a3-f393-e0a9-e50e24dcca9e",NIMBLE_PROPERTY::NOTIFY);
 rx->setCallbacks(&rxCallbacks);svc->start();auto *adv=NimBLEDevice::getAdvertising();adv->addServiceUUID(svc->getUUID());adv->enableScanResponse(true);adv->start();
}
#endif
static void say(const char *s){Serial.println(s);
#if ATLAS_BLE
 if(tx){size_t n=strlen(s);for(size_t i=0;i<n;i+=20){size_t k=n-i<20?n-i:20;tx->notify((const uint8_t*)s+i,k);}const uint8_t nl='\n';tx->notify(&nl,1);}
#endif
}
static void status(){char b[96];uint8_t rev=0,vin=0;bool p=false,l=false,o=false;
 if(!nativeOnly&&reka.firmwareRevision(rev)&&reka.i2cRead(RekaProtocol::Vin,vin)&&reka.isPowerOn(p)&&reka.isLowBatt(l)&&reka.isOvervoltage(o)){
  snprintf(b,sizeof(b),"PIC=%u VIN=%u.%u P=%d LOW=%d OV=%d",rev,vin/10,vin%10,p,l,o);say(b);
 }else say("PIC unavailable / native mode");
 snprintf(b,sizeof(b),"A=%d B=%d P0=%d P1=%d P2=%d",micro.buttonA(),micro.buttonB(),micro.analogEdge(0),micro.analogEdge(1),micro.analogEdge(2));say(b);
 if(motion){MicroBitV2::XYZ a,m;if(micro.acceleration(a)&&micro.magneticField(m)){
  snprintf(b,sizeof(b),"ACC_mg=%ld,%ld,%ld MAG_uT=%ld,%ld,%ld",long(a.x*1000),long(a.y*1000),long(a.z*1000),long(m.x),long(m.y),long(m.z));say(b);}}
}
static void stop(){if(!nativeOnly)reka.stopAll();active=false;}
static bool canMove(){bool p=false,l=false,o=false;return !nativeOnly&&ready&&micro.buttonA()&&reka.isPowerOn(p)&&p&&reka.isLowBatt(l)&&!l&&reka.isOvervoltage(o)&&!o;}
static void command(char *line,bool wireless){
 size_t n=strlen(line);while(n&&(line[n-1]=='\r'||line[n-1]=='\n'||line[n-1]==' '))line[--n]=0;
 int a,b,c;char extra;
 if(!strcmp(line,"HELP")){say("HELP STATUS STOP RGB r g b BRIGHT n PIX x y v");say("USB only, hold A: MOTOR 1|2|3 signedSpeed; SERVO 1..4|5 deg");return;}
 if(!strcmp(line,"STATUS")){status();return;}
 if(!strcmp(line,"STOP")){stop();say("STOP requested");return;}
 if(sscanf(line,"RGB %d %d %d %c",&a,&b,&c,&extra)==3){if(nativeOnly){say("ERR native mode");return;}reka.setAllRgbPixelsColor(RekaProtocol::rgb(a,b,c));say("OK");return;}
 if(sscanf(line,"BRIGHT %d %c",&a,&extra)==1){if(nativeOnly){say("ERR native mode");return;}reka.setRgbBrightness(a);say("OK");return;}
 if(sscanf(line,"PIX %d %d %d %c",&a,&b,&c,&extra)==3&&a>=0&&a<5&&b>=0&&b<5){micro.setPixel(a,b,c!=0);say("OK");return;}
 if(wireless){say("ERR BLE actuator commands disabled");return;}
 if(sscanf(line,"MOTOR %d %d %c",&a,&b,&extra)==2&&a>=1&&a<=3&&b>=-255&&b<=255){if(!canMove()){stop();say("ERR hold A / check power");return;}auto ch=a==3?MotorChannel::All:(a==1?MotorChannel::M1:MotorChannel::M2);bool ok=reka.runMotor(ch,b<0?MotorDirection::Backward:MotorDirection::Forward,b<0?-b:b);if(!ok){stop();say("ERR I2C");return;}active=true;lastAct=millis();say("OK");return;}
 if(sscanf(line,"SERVO %d %d %c",&a,&b,&extra)==2&&a>=1&&a<=5&&b>=0&&b<=180){if(!canMove()){stop();say("ERR hold A / check power");return;}bool ok=reka.setServoPosition(a==5?ServoChannel::All:static_cast<ServoChannel>(a),b);if(!ok){stop();say("ERR I2C");return;}active=true;lastAct=millis();say("OK");return;}
 say("ERR unknown or malformed command");
}
void setup(){Serial.begin(115200);micro.begin();micro.displayBegin();micro.setPixel(2,2,true);motion=micro.beginMotion();
#ifdef ATLAS_NATIVE_ONLY
 nativeOnly=true;
#else
 ready=reka.begin();
#endif
 Serial.println("ATLAS REKA gateway 0.1.0 - HELP for commands");Serial.println(ready?"PIC online":"PIC not initialized (or native mode)");
#if ATLAS_BLE
 startBle();
#endif
}
void loop(){micro.serviceDisplay();micro.serviceSpeaker();if(!nativeOnly&&reka.servicePower()){active=false;ready=false;ready=reka.stopAll();}
 if(active&&millis()-lastSafety>=100){lastSafety=millis();if(!canMove()){stop();say("STOP power/bus fault");}}
 if(active&&(!micro.buttonA()||millis()-lastAct>=1500)){stop();say("STOP deadman/timeout");}
 for(unsigned budget=0;budget<80&&Serial.available();++budget){char ch=Serial.read();if(ch=='\n'){if(!overflow){serialLine[serialLen]=0;command(serialLine,false);}else say("ERR line too long");serialLen=0;overflow=false;}else if(!overflow){if(serialLen<sizeof(serialLine)-1)serialLine[serialLen++]=ch;else overflow=true;}}
#if ATLAS_BLE
 Packet p{};if(rxQueue&&xQueueReceive(rxQueue,&p,0)==pdTRUE)command(p.data,true);
#endif
 if(millis()-lastReport>=5000){lastReport=millis();status();}
}
