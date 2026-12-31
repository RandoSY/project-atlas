// Desktop only. Compile alongside the original course tree. No hardware writes.
#include <cassert>
#include <cstring>
#include <iostream>
#include "../10_StepLab/StepLab/Walk.h"
using byte=unsigned char;
#define MOCK_FLASH
Report last{};
#include "../10_StepLab/StepLab/Journal.h"
int main(){
  Walk w;
  w.start(0,3448,false);
  for(int i=0;i<3000;i++){
    int j=i%30;
    w.observe(i*20,j==2?150:j==8?130:j==17?40:0,80);
    if(i==1499)assert(w.split(30000,3448,80));
  }
  w.stop(60000,3448,80,last);
  assert(last.total.steps==100 && last.used==2 && last.laps[0].steps==50 && last.laps[1].steps==50);
  assert(last.total.low==100 && last.total.close==100 && last.total.sum==15000);
  for(int i=0;i<39;i++)assert(last.sweep[i]==(i<=2?200:i<=13?100:0));
  assert(saveSlot());
  std::cout<<sizeof(Report)<<" bytes, 100 steps, 2 laps, 39 thresholds OK\n";
  for(unsigned id=2;id<=9;id++){
    w.start(0,3448,false); w.stop(1000,3448,80,last);
    assert(saveSlot()&&last.id==id);
  }
  Report r{};
  for(unsigned id=2;id<=9;id++)assert(readSlot(id%8,r)&&r.id==id);
  memory[1024+40]^=1;
  assert(!readSlot(1,r));
  last=Report{};
  for(int slot=0;slot<8;slot++)if(readSlot(slot,r)&&r.id>last.id)last=r;
  assert(last.id==8);
  std::cout<<"IDs 2-9 retained, damaged 9 rejected, recovered 8 (mock flash)\n";
}
