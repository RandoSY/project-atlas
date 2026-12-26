// Project ATLAS | One sketch, three USB CDC ESP32-C3 SuperMinis.
// Set ROLE for each upload, or use the three PlatformIO environments.
#define SOURCE 0
#define ALICE 1
#define BOB 2
#ifndef ROLE
#define ROLE SOURCE
#endif
#include <Arduino.h>
#include <esp_random.h>
#if ROLE != SOURCE
#include <Wire.h>
#include <Adafruit_SSD1306.h>
#include <WiFi.h>
#include <WebServer.h>
#include <HTTPClient.h>
Adafruit_SSD1306 oled(128,64,&Wire,-1);
WebServer radio(80);
const char* network="ATLAS-Q-01"; // change on BOTH stations for multiple teams
unsigned roundID=0;
uint8_t keyBitRow=0;
bool ready=false;
String frame="", result="WAIT", air="";

String bits(uint8_t x){
  String s;
  for(int i=7;i>=0;--i) s+=char('0'+((x>>i)&1));
  return s;
}
void show(){
  oled.clearDisplay(); oled.setCursor(0,0);
  oled.println(ROLE==ALICE?"ALICE / TX":"BOB / RX");
  oled.print("Pair "); oled.println(roundID,HEX);
  oled.print("Key  "); oled.println(roundID?bits(keyBitRow):String("--------"));
  oled.print("Air  "); oled.println(air);
  oled.println(result);
  oled.println(ROLE==ALICE?"Type A-Z to send":(WiFi.status()==WL_CONNECTED?"Radio linked":"Joining Alice..."));
  oled.display();
}
// Only a matching round may be decoded. Never use a pad twice.
void pollRadio(){
  if(!ready || WiFi.status()!=WL_CONNECTED) return;
  WiFiClient link;
  HTTPClient request;
  request.setTimeout(600);
  request.begin(link,String("http://")+WiFi.gatewayIP().toString()+"/air");
  if(request.GET()==200){
    String payload=request.getString();
    unsigned id,c;
    if(sscanf(payload.c_str(),"%x %x",&id,&c)==2 && id==roundID && c<256){
      air=bits(c);
      result=String("Decoded ")+char(c^keyBitRow);
      ready=false;
      Serial.println(result);
    }
  }
  request.end();
}
#endif

void setup(){
  Serial.begin(115200);
#if ROLE == SOURCE
  Serial1.begin(9600,SERIAL_8N1,4,5);
  Serial.println("Type N for a fresh pair");
#else
  Serial1.begin(9600,SERIAL_8N1,4,5);
  Wire.begin(6,7);
  if(!oled.begin(SSD1306_SWITCHCAPVCC,0x3C,true,false)){
    for(;;){ Serial.println("OLED allocation failed"); delay(1000); }
  }
  oled.setTextSize(1); oled.setTextColor(SSD1306_WHITE);
#if ROLE == ALICE
  WiFi.softAP(network); // Intentionally public classroom channel
  radio.on("/air",[](){radio.send(200,"text/plain",frame);});
  radio.begin();
  Serial.println(WiFi.softAPIP());
#else
  WiFi.begin(network);
#endif
  show();
#endif
}
void loop(){
#if ROLE == SOURCE
  if(Serial.available() && toupper(Serial.read())=='N'){
    unsigned id=esp_random()|1u, pad=esp_random()&255u;
    Serial1.printf("%08X %02X\n",id,pad);
    Serial.printf("Pair %08X distributed\n",id);
  }
#else
  if(Serial1.available()){
    String line=Serial1.readStringUntil('\n');
    unsigned id,k;
    if(sscanf(line.c_str(),"%x %x",&id,&k)==2 && id && id!=roundID && k<256){
      roundID=id; keyBitRow=k; ready=true;
      result="READY"; air="--------"; frame=""; show();
    }
  }
#if ROLE == ALICE
  radio.handleClient();
  if(Serial.available()){
    int ch=Serial.read();
    if(ready && ch>='A' && ch<='Z'){
      unsigned c=ch^keyBitRow;
      frame=String(roundID,HEX)+" "+String(c,HEX);
      air=bits(c); result=String("Sent ")+char(ch); ready=false;
      Serial.println(frame); show();
    }
  }
#else
  static unsigned long last=0;
  if(millis()-last>=800){last=millis(); pollRadio(); show();}
#endif
#endif
  delay(2);
}
