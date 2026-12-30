#include "../GY291_Bench/GY291_Bench.ino"
#include <cstdlib>
int main(int argc,char **argv){
 assert(argc==2);
 scenario=atoi(argv[1]);
 if(scenario==1)clockMs=0xffff0000;
 setup();Serial.ch='?';loop();
 if(scenario==2||scenario==3||scenario==9){assert(!ready);return 0;}
 assert(ready);
 for(position=0;position<6 && ready;position++){
   Serial.ch='F';loop();
   if(position==0 && ready){Serial.ch='F';loop();assert(faces==1);}
 }
 if(scenario<2)assert(ready && faces==63 && samples>30000);
 else assert(!ready);
}
