#pragma once
#include <stdint.h>
struct Stats {
 uint32_t ms,steps,adc,mg,sum,high,low,close,errors,gaps;
 void end(uint32_t t,int k,int l){ms=t;adc=k;mg=l;}
 void peak(int p,int flag){
  if(flag==1){steps++;sum+=p;if(unsigned(p)>high)high=p;}
  if(flag==2)low++;
  if(flag==3)close++;
 }
};
struct Report {
 uint32_t magic,check,id,initial,used;
 Stats total,laps[16];
 uint32_t sweep[39],minLevel,maxLevel;
};
static_assert(sizeof(Report)<=1024,"slot size");
inline uint32_t checksum(const Report&r){
 uint32_t v=0;
 for(unsigned i=8;i<sizeof r;i++)v=v*31+((const unsigned char*)&r)[i];
 return v;
}
struct Trial {
 int peak=0;
 uint32_t prev=0,steps=0;
 void update(uint32_t now,int m,int threshold){
  if(m>peak)peak=m;
  if(peak<10||m>threshold/2||m>=peak)return;
  if(peak>=threshold&&(!steps||now-prev>=300)){prev=now;steps++;}
  peak=0;
 }
};
struct Walk {
 Trial trials[39];
 int lo=401,hi=0;
 Stats total{},part{},parts[16]{};
 uint32_t origin=0,boundary=0,previous=0,initial=0,count=0;
 bool active=false,timed=false,waiting=false,bad=false,seen=false;
 int peak=0;
 uint32_t elapsed(uint32_t now){return active&&!waiting?now-origin:0;}
 void start(uint32_t now,int k,bool six){
  active=true;timed=waiting=six;origin=boundary=now;initial=k;count=0;
  lo=401;hi=0;for(auto &t:trials)t=Trial{};total=part=Stats{};seen=false;peak=0;
 }
 void gap(unsigned n){if(active&&!waiting){total.gaps+=n;part.gaps+=n;}}
 void fault(){bad=true;peak=0;for(auto &t:trials)t.peak=0;if(active&&!waiting){total.errors++;part.errors++;}}
 bool observe(uint32_t now,int value,int threshold){
  bad=false;
  if(waiting){peak=0;return false;}
  if(active){
   if(threshold<lo)lo=threshold;
   if(threshold>hi)hi=threshold;
   for(int i=0;i<39;i++) trials[i].update(now,value,20+10*i);
  }
  if(value>peak)peak=value;
  if(peak<10||value>threshold/2||value>=peak)return false;
  int flag=peak<threshold?2:seen&&now-previous<300?3:1;
  if(active){total.peak(peak,flag);part.peak(peak,flag);}
  peak=0;
  if(flag!=1)return false;
  previous=now;seen=true;return true;
 }
 bool split(uint32_t now,int k,int l){
  if(count>=15)return false;
  part.end(now-boundary,k,l);parts[count++]=part;part=Stats{};boundary=now;return true;
 }
 void stop(uint32_t now,int k,int l,Report&r){
  total.end(timed&&elapsed(now)>=360000?360000:elapsed(now),k,l);
  part.end(origin+total.ms-boundary,k,l);parts[count++]=part;
  uint32_t next=r.id+1;r=Report{};r.magic=0x53540102;r.id=next;r.initial=initial;
  r.used=count;r.total=total;
  for(unsigned i=0;i<count;i++)r.laps[i]=parts[i];
  r.minLevel=hi?lo:l;r.maxLevel=hi?hi:l;
  for(int i=0;i<39;i++)r.sweep[i]=trials[i].steps;
  r.check=checksum(r);active=waiting=false;
 }
};
