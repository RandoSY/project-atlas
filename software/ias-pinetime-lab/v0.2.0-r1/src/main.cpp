// IAS PineTime BLE emulator - independent, synthetic bench instrument.
// No physical sensors, Wi-Fi, OTA or file access.
#include <Arduino.h>
#include <NimBLEDevice.h>
#include <atomic>
#include <Preferences.h>
#include "config.hpp"
#define IAS_STR_I(x) #x
#define IAS_STR(x) IAS_STR_I(x)

#include "gatt_profile.hpp"
#include "ias_model.hpp"

#if defined(USING_NIMBLE_ARDUINO_HEADERS)
#include "nimble/nimble/host/services/gap/include/services/gap/ble_svc_gap.h"
#else
#include "services/gap/ble_svc_gap.h"
#endif

#ifndef IAS_REFERENCE_IDENTITY
#define IAS_REFERENCE_IDENTITY 0
#endif

#define IAS_VERSION "0.2.0"

namespace {
constexpr char VERSION[]=IAS_VERSION;
constexpr char REFERENCE[]="1.16.1";
constexpr const char* NAME= IAS_REFERENCE_IDENTITY ? "InfiniTime" : "InfiniTime-IAS-EMU";
constexpr char DFU_UUID[]="00001530-1212-efde-1523-785feabcd123";
constexpr uint16_t NO_PEER=0xffff;
static ias::Model model;
static NimBLEServer* server=nullptr;
static NimBLEAdvertising* adv=nullptr;
static NimBLECharacteristic* metrics[ias::metricCount]{};
static std::atomic<uint16_t> peer{NO_PEER};
static std::atomic<uint8_t> subscribed{0};
static std::atomic<uint32_t> connections{0}, disconnections{0}, discarded{0};
static uint32_t accepted[ias::metricCount]{}, rejected[ias::metricCount]{};
static uint32_t lastSend[ias::metricCount]{};
static uint32_t lastModel=0, advStarted=0, dropStart=0, dropDuration=0, lastAdvAttempt=0;
static bool enabled=true, slowAdv=false, advEpoch=false, ready=false;
static uint16_t previousPeer=NO_PEER;
static char line[128];static size_t lineLen=0;static bool overflow=false;

class ServerEvents : public NimBLEServerCallbacks {
    void onConnect(NimBLEServer* s,NimBLEConnInfo& info) override {
        uint16_t expected=NO_PEER;
        if(!peer.compare_exchange_strong(expected,info.getConnHandle())){
            // Single peer regardless of controller connection capacity.
            s->disconnect(info.getConnHandle());return;
        }
        subscribed.store(0);
        connections.fetch_add(1);
    }
    void onDisconnect(NimBLEServer*,NimBLEConnInfo& info,int) override {
        uint16_t expected=info.getConnHandle();
        if(peer.compare_exchange_strong(expected,NO_PEER)){
            subscribed.store(0);disconnections.fetch_add(1);
        }
    }
} serverEvents;

class TelemetryEvents : public NimBLECharacteristicCallbacks {
    void onSubscribe(NimBLECharacteristic* ch,NimBLEConnInfo& info,uint16_t subValue) override {
        if(info.getConnHandle()!=peer.load())return;
        for(size_t i=0;i<ias::metricCount;++i){
            if(ch==metrics[i]){
                uint8_t bit=1u<<i;
                if(subValue&1u)subscribed.fetch_or(bit);
                else subscribed.fetch_and(static_cast<uint8_t>(~bit));
                return;
            }
        }
    }
} telemetryEvents;

class DiscardWrites : public NimBLECharacteristicCallbacks {
    void onWrite(NimBLECharacteristic* ch,NimBLEConnInfo&) override {
        // NimBLE-Arduino's void callback cannot reject at ATT layer.
        // Erase the RAM backing value. No update, file, alert or actuator action.
        const uint8_t empty=0;
        ch->setValue(&empty,0);
        discarded.fetch_add(1);
    }
} discardWrites;

uint8_t nybble(char ch){
    if(ch>='0'&&ch<='9')return ch-'0';
    if(ch>='a'&&ch<='f')return ch-'a'+10;
    if(ch>='A'&&ch<='F')return ch-'A'+10;
    return 0;
}
void initHex(NimBLECharacteristic* ch,const char* hex) {
    uint8_t buf[64]{};
    size_t n=strlen(hex)/2;
    if(n>sizeof(buf))n=sizeof(buf);
    for(size_t i=0;i<n;++i)buf[i]=(nybble(hex[2*i])<<4)|nybble(hex[2*i+1]);
    ch->setValue(buf,n);
}
uint32_t props(uint8_t access){
    uint32_t p=0;
    if(access&ias::READ)p|=NIMBLE_PROPERTY::READ;
    if(access&ias::WRITE)p|=NIMBLE_PROPERTY::WRITE;
    if(access&ias::WRITE_NR)p|=NIMBLE_PROPERTY::WRITE_NR;
    if(access&ias::NOTIFY)p|=NIMBLE_PROPERTY::NOTIFY;
    return p;
}
bool makeGatt(){
    for(size_t i=0;i<ias::serviceCount;++i){
        const auto& def=ias::services[i];
        NimBLEService* service=server->createService(def.uuid);
        if(!service)return false;
        for(size_t j=0;j<def.count;++j){
            const auto& a=def.attrs[j];
            auto* ch=service->createCharacteristic(a.uuid,props(a.access),a.maxLen);
            if(!ch)return false;
            initHex(ch,a.hex);
            if(!IAS_REFERENCE_IDENTITY && strcmp(a.behavior,"serial_identity")==0)ch->setValue("IAS-EMU-01|" IAS_VERSION "|" IAS_STR(IAS_ENV) " " __DATE__ " " __TIME__);
            if(strcmp(a.behavior,"discard")==0)ch->setCallbacks(&discardWrites);
            ias::Metric m;
            if(ias::metricFrom(a.metric,m)){
                metrics[ias::index(m)]=ch;
                ch->setCallbacks(&telemetryEvents);
            }
        }
    }
    for(size_t i=0;i<ias::metricCount;++i)if(!metrics[i])return false;
    return server->start();
}
bool configureAdv(){
    NimBLEAdvertisementData data, response;
    // Same service advertisement layout as release 1.16.1, with isolated lab name.
    if(!data.setFlags(0x06) || !data.setCompleteServices(NimBLEUUID("180d")) ||
       !data.setCompleteServices(NimBLEUUID(DFU_UUID)) || !data.addTxPower() ||
       !response.setName(NAME))return false;
    adv->enableScanResponse(true);
    return adv->setAdvertisementData(data)&&adv->setScanResponseData(response);
}
bool startAdv(bool slow){
    if(!enabled||peer.load()!=NO_PEER)return false;
    // Units are 0.625 ms, matching reference interval bounds.
    adv->setMinInterval(slow?1636:32);
    adv->setMaxInterval(slow?1651:47);
    if(!adv->start())return false;
    slowAdv=slow;
    return true;
}
void radioOff(uint32_t now,uint32_t duration){
    enabled=false;dropStart=now;dropDuration=duration;advEpoch=false;
    if(adv->isAdvertising())adv->stop();
    uint16_t h=peer.load();
    if(h!=NO_PEER)server->disconnect(h);
}
void radioOn(){
    enabled=true;dropDuration=0;advEpoch=false;
}
void serviceRadio(uint32_t now){
    if(!enabled&&dropDuration&&ias::elapsed(now,dropStart,dropDuration)){
        radioOn();Serial.println("EVENT radio restored");
    }
    uint16_t h=peer.load();
    if(h!=previousPeer){
        if(h!=NO_PEER){Serial.println("EVENT connected");advEpoch=false;}
        else {Serial.println("EVENT disconnected");advEpoch=false;}
        previousPeer=h;
    }
    if(!enabled){
        if(adv->isAdvertising())adv->stop();
        if(h!=NO_PEER && ias::elapsed(now,lastAdvAttempt,1000)){
            lastAdvAttempt=now;server->disconnect(h);
        }
        return;
    }
    if(h!=NO_PEER)return;
    if(!adv->isAdvertising()){
        if(!ias::elapsed(now,lastAdvAttempt,500))return;
        lastAdvAttempt=now;
        if(!advEpoch){advStarted=now;slowAdv=false;advEpoch=true;}
        bool slow=ias::elapsed(now,advStarted,30000);
        if(!startAdv(slow))Serial.println("WARN advertising start failed; retry");
    }else if(!slowAdv&&advEpoch&&ias::elapsed(now,advStarted,30000)){
        adv->stop(); // main loop restarts slow; no callback reentrancy.
        lastAdvAttempt=now-500u;
    }
}
void updateValues(){
    for(size_t i=0;i<ias::metricCount;++i){
        auto p=model.packet(static_cast<ias::Metric>(i));
        metrics[i]->setValue(p.bytes,p.size);
    }
}
void publish(uint32_t now,bool force=false){
    const uint16_t h=peer.load();uint8_t mask=subscribed.load();
    if(h==NO_PEER||!enabled)return;
    for(size_t i=0;i<ias::metricCount;++i){
        auto m=static_cast<ias::Metric>(i);
        if(!(mask&(1u<<i))||model.isPaused(m))continue;
        if(!force&&!ias::elapsed(now,lastSend[i],model.period[i]))continue;
        lastSend[i]=now;
        const bool fault=model.hasFault(m);
        auto p=fault?ias::Model::invalidPacket(m):model.packet(m);
        // Explicit payload means malformed notifications never poison readable snapshots.
        if(metrics[i]->notify(p.bytes,p.size,h)){
            ++accepted[i]; if(fault)model.fault&=static_cast<uint8_t>(~(1u<<i));
        }else ++rejected[i];
    }
}
Preferences prefs;
bool storage=false;
void restore(){
    storage=prefs.begin("ias-lab",false);
    if(!storage){Serial.println("WARN settings unavailable");return;}
    if(!prefs.isKey("config"))return;
    uint8_t buf[ias::settingsBytes]{};
    if(!ias::decodeSettings(model,buf,prefs.getBytes("config",buf,sizeof(buf))))
        Serial.println("WARN settings invalid, using defaults");
}
void status(){
    Serial.printf("STATUS {\"synthetic\":true,\"firmware\":\"%s\",\"build\":\"%s\",\"uptime_ms\":%lu,\"name\":\"%s\",\"reference\":\"%s\",\"address\":\"%s\",\"profile\":\"%s\",\"radio\":%s,\"connected\":%s,\"subscribed_mask\":%u,\"paused_mask\":%u,\"fault_mask\":%u,\"hr\":%u,\"battery\":%u,\"steps\":%lu,\"motion\":[%d,%d,%d],\"period_ms\":[%lu,%lu,%lu,%lu],\"notify_accepted\":[%lu,%lu,%lu,%lu],\"notify_failed\":[%lu,%lu,%lu,%lu],\"connections\":%lu,\"disconnections\":%lu,\"discarded_writes\":%lu,\"heap_free\":%lu,\"heap_min\":%lu}\n",
      VERSION,IAS_STR(IAS_ENV) " " __DATE__ " " __TIME__,(unsigned long)millis(),NAME,REFERENCE,NimBLEDevice::getAddress().toString().c_str(),ias::profileName(model.profile),enabled?"true":"false",peer.load()!=NO_PEER?"true":"false",
      (unsigned)subscribed.load(),(unsigned)model.paused,(unsigned)model.fault,(unsigned)model.hr,(unsigned)model.battery,
      (unsigned long)model.steps,(int)model.x,(int)model.y,(int)model.z,
      (unsigned long)model.period[0],(unsigned long)model.period[1],(unsigned long)model.period[2],(unsigned long)model.period[3],
      (unsigned long)accepted[0],(unsigned long)accepted[1],(unsigned long)accepted[2],(unsigned long)accepted[3],
      (unsigned long)rejected[0],(unsigned long)rejected[1],(unsigned long)rejected[2],(unsigned long)rejected[3],
      (unsigned long)connections.load(),(unsigned long)disconnections.load(),(unsigned long)discarded.load(),
      (unsigned long)ESP.getFreeHeap(),(unsigned long)ESP.getMinFreeHeap());
}
void help(){
    Serial.println("Commands (case sensitive; Enter):");
    Serial.println("  help | status | reset | publish | reboot | save | forget");
    Serial.println("  profile manual|idle|walk|exercise");
    Serial.println("  set hr 0..255 | set battery 0..100 | set steps 0..4294967295");
    Serial.println("  set motion X Y Z   (int16, 1024 raw units = 1g)");
    Serial.println("  pause/resume hr|battery|steps|motion|all");
    Serial.println("  invalid hr|battery|steps|motion  (one malformed notify)");
    Serial.println("  period hr|battery|steps|motion 100..60000  (milliseconds)");
    Serial.println("  radio off|on | drop 1..3600  (seconds; advertising resumes; central reconnects)");
}
void execute(const char* cmd,uint32_t now){
    auto r=ias::command(model,cmd);
    if(!r.ok){Serial.printf("ERR %s\n",r.message);return;}
    updateValues();
    switch(r.action){
        case ias::Action::Help:help();break;
        case ias::Action::Status:status();break;
        case ias::Action::Publish:publish(now,true);break;
        case ias::Action::RadioOff:radioOff(now,0);break;
        case ias::Action::RadioOn:radioOn();break;
        case ias::Action::Drop:radioOff(now,r.arg);break;
        case ias::Action::Save:
        case ias::Action::Forget:{
            if(!storage){Serial.println("ERR settings unavailable");return;}
            bool ok;
            if(r.action==ias::Action::Save){
                uint8_t buf[ias::settingsBytes]{};
                ias::encodeSettings(model,buf);
                ok=prefs.putBytes("config",buf,sizeof(buf))==sizeof(buf);
            }else ok=!prefs.isKey("config")||prefs.remove("config");
            Serial.println(ok?"OK":"ERR storage operation failed");
            return;
        }
        case ias::Action::Reboot:
            Serial.println("OK reboot");Serial.flush();delay(50);ESP.restart();return;
        default:break;
    }
    Serial.println("OK");
}
void serialInput(uint32_t now){
    // Bounded per iteration; no serial traffic can stall BLE maintenance indefinitely.
    for(int i=0;i<128&&Serial.available();++i){
        int b=Serial.read();if(b<0)break;
        if(b=='\r'||b=='\n'){
            if(overflow)Serial.println("ERR line too long");
            else if(lineLen){line[lineLen]='\0';execute(line,now);}
            lineLen=0;overflow=false;
        }else if(b==8||b==127){
            if(!overflow&&lineLen)--lineLen;
        }else if(b>=32&&b<=126){
            if(lineLen<sizeof(line)-1&&!overflow)line[lineLen++]=static_cast<char>(b);
            else overflow=true;
        }
    }
}
} // namespace
void setup(){
    Serial.begin(115200);
    // Do not wait for a serial host: unattended operation is required.
    delay(250);
    Serial.printf("\nIAS PineTime BLE Emulator %s; reference %s; SYNTHETIC DATA ONLY\n",VERSION,REFERENCE);
    restore();
    if(!NimBLEDevice::init(NAME)){Serial.println("FATAL NimBLE initialization failed");return;}
    // Lab Just Works pairing, optional encryption; reference watch uses display passkey.
    // No reuse of real watch MAC or keys. See compatibility notes.
    NimBLEDevice::setSecurityAuth(true,false,true);
    server=NimBLEDevice::createServer();
    if(!server){Serial.println("FATAL server allocation failed");return;}
    server->setCallbacks(&serverEvents,false);
    server->advertiseOnDisconnect(false);
    if(ble_svc_gap_device_appearance_set(0x00c2)!=0)Serial.println("WARN GAP appearance not set");
    if(!makeGatt()){Serial.println("FATAL GATT registration failed");return;}
    adv=NimBLEDevice::getAdvertising();
    if(!adv||!configureAdv()){Serial.println("FATAL advertising configuration failed");return;}
    updateValues();
    uint32_t now=millis();lastModel=now;lastAdvAttempt=now-500u;
    ready=true;
    Serial.printf("READY name=%s address=%s application_services=%u synthetic=true\n",
        NAME,NimBLEDevice::getAddress().toString().c_str(),(unsigned)ias::serviceCount);
    help();
}
void loop(){
    const uint32_t now=millis();
    if(!ready){
        // Do not dereference partially initialized attributes on error.
        if(Serial.available()){
            int b=Serial.read();
            if(b=='r')ESP.restart();
        }
        delay(20);return;
    }
    model.advance(now-lastModel);lastModel=now;
    serialInput(now);
    serviceRadio(now);
    static uint32_t lastRead=0;
    if(ias::elapsed(now,lastRead,50)){lastRead=now;updateValues();}
    publish(now);
    delay(10);
}
