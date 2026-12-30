#pragma once
static int scenario,position;
struct Bus{
 uint8_t mem[256]={},a,r,n,buf[2];
 int tick=0;
 void begin(){mem[0]=scenario==2?0:0xE5;}
 void setClock(int hz){assert(hz==100000);}
 void beginTransmission(uint8_t v){a=v;n=0;}
 void write(uint8_t v){buf[n++]=v;}
 int endTransmission(bool stop=true){
   if(scenario!=9 && a!=(scenario==1?0x1D:0x53))return 2;
   if(scenario==3)return 2;
   if(n)r=buf[0];
   if(n==2)mem[r]=buf[1];
   return 0;
 }
 int requestFrom(uint8_t addr,uint8_t count){
   if(scenario==4 && tick>700)return 0;
   if(scenario==8 && tick>900)mem[0x31]=0;
   if(r==0x30){
     delay(scenario==7?13:10);
     mem[r]=scenario==5?0:128;
   }
   if(r==0x32){
     tick++;
     for(int i=0;i<3;i++){
       int v=i==position/2?(position%2?-256:256):0;
       if(i==0 && scenario!=6)v+=tick%2;
       if(scenario==10 && tick==750)v=0;
       mem[r+2*i]=v&255;mem[r+2*i+1]=(uint16_t)v>>8;
     }
   }
   return count;
 }
 int read(){return mem[r++];}
} Wire;
