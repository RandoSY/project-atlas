// Experimental ROOT RT0 transport profile. This is not the ASCII UART console.
#include <Arduino.h>
#include <AtlasRekaBit.h>
#include <RootPacket.h>
#include <NimBLEDevice.h>
#include <freertos/queue.h>
#include <atomic>
using namespace atlas;
using namespace atlas::root;
#ifndef ROOT_MAX_PWM
#define ROOT_MAX_PWM 60
#endif
#ifndef ROOT_MMPS_AT_MAX_PWM
#define ROOT_MMPS_AT_MAX_PWM 0
#endif
#ifndef ROOT_ENABLE_MOTORS
#define ROOT_ENABLE_MOTORS 0
#endif
static_assert(ROOT_MAX_PWM>0&&ROOT_MAX_PWM<=255,"PWM limit");
static_assert(ROOT_MMPS_AT_MAX_PWM>=0&&ROOT_MMPS_AT_MAX_PWM<=10000,"calibration range");
static const char *name="ATLAS-REKA-RT0";
static const char *serial="AR0000000001"; // Bench ID; change per physical robot.
static RekaBit reka; static MicroBitV2 micro;
static NimBLECharacteristic *tx=nullptr;static NimBLEServer *server=nullptr;
static QueueHandle_t queue=nullptr;static std::atomic<bool> connected(false),fault(false);
static bool ready=false,active=false;static int left=0,right=0;
static uint32_t lastMotion=0,lastSafety=0;static uint8_t events[16]={},eventId=0,lastTouch=0;
static bool noteActive=false;static uint8_t noteId=0;static uint32_t noteStart=0,noteMs=0;
struct Raw {uint8_t b[20];};
class Rx:public NimBLECharacteristicCallbacks{void onWrite(NimBLECharacteristic *c,NimBLEConnInfo &)override{auto v=c->getValue();if(v.size()!=20||!queue)return;Raw p;memcpy(p.b,v.data(),20);if(xQueueSend(queue,&p,0)!=pdTRUE)fault=true;}}rx;
class Conn:public NimBLEServerCallbacks{void onConnect(NimBLEServer *,NimBLEConnInfo &)override{fault=true;connected=true;}void onDisconnect(NimBLEServer *,NimBLEConnInfo &,int)override{connected=false;fault=true;NimBLEDevice::startAdvertising();}}conn;
static void send(Packet &p){if(tx&&connected){p.seal();tx->notify(p.b,20);}}
static void halt(){left=right=0;active=false;reka.stopAll();}
static void finishNote(){if(noteActive){Packet p(5,0,noteId);send(p);noteActive=false;}micro.speakerOff();}
static bool safe(){bool p=false,l=false,o=false;return ROOT_ENABLE_MOTORS&&ROOT_MMPS_AT_MAX_PWM>0&&ready&&connected&&!fault&&micro.buttonA()&&reka.isPowerOn(p)&&p&&reka.isLowBatt(l)&&!l&&reka.isOvervoltage(o)&&!o;}
static bool wheel(MotorChannel c,int v){int p=pwmFor(v,ROOT_MMPS_AT_MAX_PWM,ROOT_MAX_PWM);return reka.runMotor(c,p<0?MotorDirection::Backward:MotorDirection::Forward,p<0?-p:p);}
static void drive(int l,int r){if(!l&&!r){halt();return;}if(!safe()){halt();Serial.println("ROOT motor denied (calibration / hold A / power)");return;}if(!wheel(MotorChannel::M1,l)||!wheel(MotorChannel::M2,r)){halt();Serial.println("ROOT bus fault");return;}left=l;right=r;active=true;lastMotion=millis();}
static bool enabled(unsigned d){return (events[15-d/8]&(1u<<(d%8)))!=0;}
static void reset(){halt();micro.speakerOff();noteActive=false;reka.clearAllRgbPixels();memset(events,0,sizeof(events));events[15]=1;events[13]=2;}
static void receive(const Packet &q){Packet p(q.b[0],q.b[1],q.b[2]);const auto d=q.b[0],c=q.b[1];
 if(d==0){switch(c){case 0:if(q.b[3]!=0xa5)return;p.b[3]=0xa5;p.b[4]=0;p.b[5]=2;p.b[6]=2;p.b[10]=1;send(p);return;case 2:p.putText(name);send(p);return;case 3:reset();return;case 6:reset();if(server){auto peers=server->getPeerDevices();for(auto h:peers)server->disconnect(h);}return;case 7:case 9:for(unsigned i=0;i<16;i++)events[i]=c==7?uint8_t(events[i]|q.b[i+3]):uint8_t(events[i]&~q.b[i+3]);events[15]|=1;return;case 11:memcpy(p.b+3,events,16);send(p);return;case 14:p.putText(serial,12);send(p);return;case 15:p.putText("ATLAS-REKA");send(p);return;default:break;}}
 if(d==1){if(c==4){drive(clampSpeed(q.i32(3)),clampSpeed(q.i32(7)));return;}if(c==6){drive(clampSpeed(q.i32(3)),right);return;}if(c==7){drive(left,clampSpeed(q.i32(3)));return;}if(c==8||c==12||c==27){halt();Serial.println("ROOT distance/angle/arc unsupported: add wheel feedback; no fake completion");return;}}
 if(d==3&&c==2){if(q.b[3]<=1){reka.setAllRgbPixelsColor(q.b[3]?RekaProtocol::rgb(q.b[4],q.b[5],q.b[6]):0);return;}Serial.println("ROOT LED animation unsupported");return;}
 if(d==5&&c==0){finishNote();noteId=q.b[2];noteMs=q.u16(7);noteStart=millis();noteActive=true;uint32_t f=q.u32(3);micro.speakerTone(f>2000?2000:f,noteMs);return;}
 if(d==5&&c==1){finishNote();return;}
 if(d==16&&c==1){MicroBitV2::XYZ a;if(micro.acceleration(a)){p.put32(3,millis());p.put16(7,uint16_t(int16_t(a.x*1000)));p.put16(9,uint16_t(int16_t(a.y*1000)));p.put16(11,uint16_t(int16_t(a.z*1000)));send(p);}return;}
 Serial.print("ROOT unsupported device/command ");Serial.print(d);Serial.print('/');Serial.println(c);
}
static void startBle(){queue=xQueueCreate(12,sizeof(Raw));if(!queue){Serial.println("ROOT queue allocation failed");return;}NimBLEDevice::init(name);server=NimBLEDevice::createServer();server->setCallbacks(&conn);
 auto *ident=server->createService("48c5d828-ac2a-442d-97a3-0c9822b04979");ident->start();
 auto *info=server->createService("180a");info->createCharacteristic("2a25",NIMBLE_PROPERTY::READ)->setValue(serial);info->createCharacteristic("2a26",NIMBLE_PROPERTY::READ)->setValue("0.2.0");info->createCharacteristic("2a27",NIMBLE_PROPERTY::READ)->setValue("microbit V2");info->createCharacteristic("2a29",NIMBLE_PROPERTY::READ)->setValue("ATLAS");info->start();
 auto *uart=server->createService("6e400001-b5a3-f393-e0a9-e50e24dcca9e");auto *r=uart->createCharacteristic("6e400002-b5a3-f393-e0a9-e50e24dcca9e",NIMBLE_PROPERTY::WRITE|NIMBLE_PROPERTY::WRITE_NR,20);r->setCallbacks(&rx);tx=uart->createCharacteristic("6e400003-b5a3-f393-e0a9-e50e24dcca9e",NIMBLE_PROPERTY::NOTIFY,20);uart->start();auto *ad=NimBLEDevice::getAdvertising();ad->addServiceUUID(ident->getUUID());ad->enableScanResponse(true);ad->start();}
void setup(){Serial.begin(115200);micro.begin();micro.displayBegin();micro.setPixel(2,2,true);micro.beginMotion();ready=reka.begin();reset();startBle();Serial.println("ATLAS ROOT protocol preview; motion disabled by default");}
void loop(){micro.serviceDisplay();micro.serviceSpeaker();if(fault.exchange(false)){reset();if(queue)xQueueReset(queue);}if(reka.servicePower()){halt();ready=reka.stopAll();}if(active&&(!connected||!micro.buttonA()||millis()-lastMotion>=1500)){halt();}if(active&&millis()-lastSafety>=100){lastSafety=millis();if(!safe())halt();}
 Raw raw;for(unsigned i=0;i<4&&queue&&connected&&xQueueReceive(queue,&raw,0)==pdTRUE;i++){Packet q;if(q.decode(raw.b,20))receive(q);else {halt();Serial.println("ROOT bad CRC");}}
 if(noteActive&&millis()-noteStart>=noteMs)finishNote();uint8_t t=(micro.buttonA()?0x80:0)|(micro.buttonB()?0x40:0);if(t!=lastTouch){lastTouch=t;if(enabled(17)){Packet p(17,0,eventId++);p.put32(3,millis());p.b[7]=t;send(p);}}}
