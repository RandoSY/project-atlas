// Use NVS managed by Arduino-ESP32. Each module retains its own history.
#pragma once
#include <Preferences.h>
static Preferences store;
static bool opened=false;
bool storageReady(){if(!opened) opened=store.begin("steplabB",false);return opened;}
bool readSlot(int slot,Report &r){
 if(unsigned(slot)>=8 || !storageReady())return false;
 char key[]="walk0";key[4]+=slot;
 return store.getBytesLength(key)==sizeof r && store.getBytes(key,&r,sizeof r)==sizeof r
  && r.magic==0x53540102 && r.id && r.id%8==unsigned(slot) && r.used<=16 && r.check==checksum(r);
}
bool saveSlot(){
 if(!storageReady())return false;
 int slot=last.id%8;char key[]="walk0";key[4]+=slot;
 if(store.putBytes(key,&last,sizeof last)!=sizeof last)return false;
 Report test;return readSlot(slot,test)&&test.id==last.id&&test.check==last.check;
}
