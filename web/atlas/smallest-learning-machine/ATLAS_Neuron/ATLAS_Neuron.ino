// ATLAS Neuron 1.0 | Arduino Uno R3 | Serial Monitor 115200 baud
// D2 and D3 each switch to GND. D8 -> 330 ohms -> LED anode, cathode -> GND.
// The built-in LED mirrors D8. No libraries, no EEPROM writes.
const byte PIN_A=2, PIN_B=3, LAMP=8;
int wA=0, wB=0, bias=0;
unsigned long steps=0, lastChange=0;
byte live=255, candidate=255;
bool xorLesson=false, fixedNet=false;

byte switches() {
  return (digitalRead(PIN_A)==LOW ? 2 : 0) | (digitalRead(PIN_B)==LOW ? 1 : 0);
}
void pairText(byte r) { Serial.print(r>>1); Serial.print(r&1); }
int score(byte r) { return (r>>1)*wA + (r&1)*wB + bias; }
byte fire(int s) { return s>=0; }
// Teacher supplies labels only. The single neuron predicts from its weights.
byte target(byte r) { return xorLesson ? (r==1 || r==2) : (r!=0); }
byte network(byte r) {
  int sum=(r>>1)+(r&1);
  int any=fire(sum-1), both=fire(sum-2);
  return fire(any-both-1);
}
byte predict(byte r) { return fixedNet ? network(r) : fire(score(r)); }
void light() {
  byte v=predict(live);
  digitalWrite(LAMP,v); digitalWrite(LED_BUILTIN,v);
}
void weights() {
  Serial.print('['); Serial.print(wA); Serial.print(F(", "));
  Serial.print(wB); Serial.print(F(", ")); Serial.print(bias); Serial.print(']');
}
void progress() {
  byte hits=0;
  Serial.print(F("Outputs 00 01 10 11 = "));
  for(byte i=0;i<4;i++) {
    byte v=predict(i); Serial.print(v); hits+=(v==target(i));
  }
  Serial.print(F("   ")); Serial.print(hits); Serial.println(F("/4 correct"));
  if(!fixedNet) {
    if(hits==4) Serial.println(F("Learned! Flip switches to test. No training needed."));
    Serial.print(F("Next: set AB=")); pairText(steps%4); Serial.println(F(" and send n"));
  }
}
void inspect() {
  light();
  Serial.print(F("AB=")); pairText(live);
  if(fixedNet) {
    int sum=(live>>1)+(live&1);
    Serial.print(F("  FIXED  ANY=")); Serial.print(fire(sum-1));
    Serial.print(F("  BOTH=")); Serial.print(fire(sum-2));
  } else {
    Serial.print(F("  [wA, wB, bias]=")); weights();
    Serial.print(F("  score=")); Serial.print(score(live));
  }
  Serial.print(F("  LED=")); Serial.print(predict(live));
  Serial.print(F("  target=")); Serial.println(target(live));
}
void train() {
  if(fixedNet) {Serial.println(F("Fixed network. Send o or x to train one neuron.")); return;}
  if(live!=steps%4) {
    Serial.print(F("No update. Set AB="));pairText(steps%4);Serial.println(F(" then send n."));return;
  }
  int a=live>>1, b=live&1, old=score(live);
  int output=fire(old), error=target(live)-output;
  Serial.print(F("\nSTEP "));Serial.print(++steps); Serial.print(F("   AB="));pairText(live);
  Serial.print(F("   Before ")); weights(); Serial.println();
  Serial.print(F("Score = ")); Serial.print(a); Serial.print('*'); Serial.print(wA);
  Serial.print(F(" + ")); Serial.print(b); Serial.print('*'); Serial.print(wB);
  Serial.print(F(" + (")); Serial.print(bias); Serial.print(F(") = ")); Serial.println(old);
  Serial.print(F("Error = target "));Serial.print(target(live)); Serial.print(F(" - LED "));
  Serial.print(output); Serial.print(F(" = ")); Serial.println(error);

  // The entire learning rule. An open switch contributes zero.
  wA += error*a;
  wB += error*b;
  bias += error;

  light();
  Serial.print(F("Change [")); Serial.print(error*a); Serial.print(F(", "));
  Serial.print(error*b); Serial.print(F(", ")); Serial.print(error); Serial.println(']');
  Serial.print(F("After  "));weights();Serial.print(F("   score=")); Serial.print(score(live));
  Serial.print(F("   LED=")); Serial.println(predict(live));
  progress();
}
void startLesson(char mode) {
  fixedNet=mode=='3'; xorLesson=mode!='o';
  wA=wB=bias=0;steps=0;
  if(fixedNet) Serial.println(F("Three fixed neurons: XOR. Flip switches to trace."));
  else Serial.println(xorLesson?F("Train XOR from zero"):F("Train OR from zero"));
  inspect();progress();
}
void help() {
  Serial.println(F("\nATLAS NEURON | 0=open 1=closed | LED on at score >= 0"));
  Serial.println(F("n=teach next row   p=inspect   v=verify all rows"));
  Serial.println(F("o=restart OR   x=restart XOR   3=fixed XOR   h=help"));
}
void setup() {
  pinMode(PIN_A,INPUT_PULLUP);pinMode(PIN_B,INPUT_PULLUP);
  pinMode(LAMP,OUTPUT);pinMode(LED_BUILTIN,OUTPUT);
  Serial.begin(115200);delay(40);
  candidate=live=switches();help();startLesson('o');
}
void loop() {
  byte sample=switches();
  if(sample!=candidate) {candidate=sample;lastChange=millis();}
  bool stable=millis()-lastChange>=30;
  if(stable && live!=candidate) {live=candidate; inspect();}
  if(!Serial.available()) return;
  char cmd=Serial.read();
  if(cmd=='\n'||cmd=='\r'||cmd==' '||cmd=='\t') return;
  if(cmd>='A'&&cmd<='Z') cmd+='a'-'A';
  if(cmd=='h'||cmd=='?') {help();return;}
  if(!stable) {Serial.println(F("Wait for switches to settle, then resend."));return;}
  switch(cmd) {
    case 'n':train();break;
    case 'o':case 'x':case '3':startLesson(cmd);break;
    case 'p':inspect();progress();break;
    case 'v':
      Serial.println(F("AB  target  output"));
      for(byte i=0;i<4;i++) {
        pairText(i); Serial.print(F("     "));Serial.print(target(i));
        Serial.print(F("       "));Serial.println(predict(i));
      }
      progress();break;
    default:help();
  }
}
