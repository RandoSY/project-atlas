#pragma once
// Upper 8 KiB of 62 KiB code flash, above the validated XIAO image.
// Only page operations. Never mass erase. Commit first page last.
#ifndef MOCK_FLASH
#include <ch32x035_flash.h>
extern "C" char _data_lma, _data_vma, _edata, _sinit;
bool fits(){
 return uintptr_t(&_sinit)==0x4000 && uintptr_t(&_data_lma)>=0x4000 &&
   uintptr_t(&_data_lma)+uintptr_t(&_edata)-uintptr_t(&_data_vma)<=0xd800;
}
const byte* location(unsigned slot){return (const byte*)(0x0800d800u+slot*1024);}
void pageWrite(const byte *dest,const uint32_t *data){
 uint32_t addr=uintptr_t(dest);
 if(addr<0x0800d800||addr>=0x0800f800||(addr&255))return;
 noInterrupts();
 FLASH_Unlock_Fast();
 FLASH_ErasePage_Fast(addr);
 FLASH_BufReset();
 for(int j=0;j<64;j++)FLASH_BufLoad(addr+4*j,data[j]);
 FLASH_ProgramPage_Fast(addr);
 FLASH_Lock_Fast();
 FLASH_Lock();
 interrupts();
}
#else
byte memory[8192];
bool fits(){return true;}
byte* location(unsigned i){return memory+1024*i;}
void pageWrite(const byte *dest,const uint32_t *data){memcpy((void*)dest,data,256);}
#endif
bool readSlot(int slot,Report &r){
 if(!fits()||unsigned(slot)>=8)return false;
 memcpy(&r,location(slot),sizeof r);
 return r.magic==0x53540102 && r.id && r.id%8==unsigned(slot) && r.used<=16 && r.check==checksum(r);
}
bool saveSlot(){
 if(!fits())return false;
 const byte *addr=location(last.id%8);
 uint32_t words[64];
 for(int i=(sizeof last-1)/256;i>=0;i--){
  memset(words,255,sizeof words);
  unsigned n=sizeof last-256*i;
  memcpy(words,(byte*)&last+256*i,n>256?256:n);
  pageWrite(addr+256*i,words);
  if(memcmp(words,addr+256*i,256))return false;
 }
 Report test;
 return readSlot(last.id%8,test)&&test.id==last.id;
}
