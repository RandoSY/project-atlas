// Project ATLAS | Apollo NOR bench 1.0 | Arduino Uno R3
// A,B,C closed to GND read as 1. The LED always shows the model's prediction.
// The teacher knows NOR. Only the adjustable weights and bias drive the LED.
const byte led = 8;
int w[3], bias;
byte row, steps, previous = 255;
bool trained;
int bitAt(byte x, byte i) { return (x >> (2-i)) & 1; }
int score(byte x) {
  int s = bias;
  for (byte i=0;i<3;i++) s += w[i]*bitAt(x,i);
  return s;
}
byte correct() {
  byte n=0;
  for (byte x=0;x<8;x++) n += ((score(x)>=0)==(x==0));
  return n;
}
void bits(byte x) { for (byte i=0;i<3;i++) Serial.print(bitAt(x,i)); }
void prompt() {
  if (trained) Serial.println(F("8/8. Frozen! Try all switches. r resets."));
  else { Serial.print(F("Set ABC=")); bits(row); Serial.println(F(" then send n")); }
}
void restart() {
  for (byte i=0;i<3;i++) w[i]=0;
  row=steps=bias=0; trained=false; previous=255;
  Serial.println(F("ATLAS / APOLLO NOR | A D2  B D3  C D4"));
  Serial.println(F("Left=0 Right=1 | n teach | r reset"));
  Serial.println(F("Weights 0 0 0 | bias 0 | 1/8 correct"));
  prompt();
}
void setup() {
  Serial.begin(9600);
  for (byte pin=2;pin<=4;pin++) pinMode(pin,INPUT_PULLUP);
  pinMode(led,OUTPUT); pinMode(LED_BUILTIN,OUTPUT);
  restart();
}
void loop() {
  byte x=0;
  for (byte pin=2;pin<=4;pin++) x=2*x+(digitalRead(pin)==LOW);
  int s=score(x), y=(s>=0);
  digitalWrite(led,y); digitalWrite(LED_BUILTIN,y);
  if (x!=previous) {
    previous=x; Serial.print(F("ABC=")); bits(x);
    Serial.print(F(" score=")); Serial.print(s); Serial.print(F(" LED=")); Serial.println(y);
  }
  if (Serial.available()) {
    char c=Serial.read();
    if (c=='r'||c=='R') restart();
    if (c=='n'||c=='N') {
      if (!trained && row==x) {
        int target=(x==0), e=target-y;
        Serial.print('#'); Serial.print(++steps); Serial.print(' '); bits(x);
        Serial.print(F(" predicted=")); Serial.print(y); Serial.print(F(" target="));
        Serial.print(target); Serial.print(F(" error=")); Serial.println(e);
        Serial.print(F("Weights "));
        for (byte i=0;i<3;i++) {
          w[i]+=e*bitAt(x,i); Serial.print(w[i]); Serial.print(' ');
        }
        bias+=e; Serial.print(F("| bias ")); Serial.print(bias);
        byte n=correct(); Serial.print(F(" | ")); Serial.print(n); Serial.println(F("/8 correct"));
        row=(row+1)%8; trained=(n==8); previous=255;
      } else if (!trained) Serial.println(F("Wrong row. No update."));
      prompt();
    }
  }
  delay(30);
}
