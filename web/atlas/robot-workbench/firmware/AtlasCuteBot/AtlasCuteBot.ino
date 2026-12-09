// ATLAS timed-drive adapter for standard ELECFREAKS CuteBot and micro:bit v2.
// Arduino IDE: BBC micro:bit V2 (h2zero n-able); NimBLE-Arduino 2.5.0.
#include <Arduino.h>
#include <Wire.h>
#include <NimBLEDevice.h>
#include <atomic>
#include <cstdio>
#include <cstring>

#include "AtlasMicrobitBLE.h"
static uint32_t deadline;
static bool moving;

static bool wheel(uint8_t number, int power) {
    const uint8_t msg[] = {number, uint8_t(power > 0 ? 2 : 1),
                           uint8_t(power < 0 ? -power : power), 0};
    Wire.beginTransmission(0x10);
    Wire.write(msg, sizeof(msg));
    return Wire.endTransmission() == 0;
}

static bool brake() {
    moving = false;
    const bool left = wheel(1, 0);
    const bool right = wheel(2, 0);
    return left && right;
}

// Standard CuteBot sonar on the edge connector, as in ELECFREAKS pxt-cutebot.
struct WallPoint { uint32_t elapsed; int mm; char phase; };
static WallPoint points[32];
static int count;
static bool tracking, settling;
static uint32_t started, nextPing;
static int rangeMM() {
    digitalWrite(8, LOW); delayMicroseconds(2);
    digitalWrite(8, HIGH); delayMicroseconds(10); digitalWrite(8, LOW);
    const unsigned long us = pulseIn(12, HIGH, 15000);
    return us ? int((us * 343UL + 1000) / 2000) : -1;
}
static void sample(char phase) {
    if (count >= 32) return;
    const uint32_t t = millis() - started;
    points[count++] = {t, rangeMM(), phase};
    nextPing = millis() + 70;
}
static void doneTrace() {
    sample('E'); tracking = settling = false;
    char result[20]; snprintf(result, sizeof(result), "N %d\n", count); reply(result);
}

void setup() {
    pinMode(8, OUTPUT); pinMode(12, INPUT);
    Wire.begin(); // External edge connector: P20 SDA, P19 SCL
    brake();
    beginAtlasBLE("AT-cutebot");
}

void loop() {
    if (linkLost.exchange(false)) {
        tracking = settling = false;
        brake();
        ready.store(false);
        NimBLEDevice::startAdvertising();
    }
    if (ready.load()) {
        char line[sizeof(commandBuffer)];
        memcpy(line, commandBuffer, sizeof(line));
        ready.store(false);
        line[strcspn(line, "\r\n")] = 0;
        int left, right, ms;
        char extra;
        if (!strcmp(line, "I")) reply("cutebot\n");
        else if (!strcmp(line, "S")) {tracking = settling = false; reply(brake() ? "OK\n" : "ERR I2C\n");}
        else if (sscanf(line, "G %d %c", &left, &extra)==1 && left>=0 && left<count && !tracking) {
            const auto pt = points[left]; char result[21];
            snprintf(result,sizeof(result),"%c %lu %d\n",pt.phase,(unsigned long)pt.elapsed,pt.mm); reply(result);
        } else if (sscanf(line,"W %d %d %c",&left,&ms,&extra)==2 && left>=1 && left<=40 &&
                   ms>=200 && ms<=1500 && !moving && !tracking) {
            count=0; started=millis(); sample('B');
            if (points[0].mm < 350) reply("ERR wall baseline\n");
            else if (wheel(1,left) && wheel(2,left)) {
                moving = tracking = true; deadline = millis()+ms;
            } else {brake(); reply("ERR I2C\n");}
        }
        else if (sscanf(line, "D %d %d %d %c", &left, &right, &ms, &extra) == 3 &&
                 left >= -100 && left <= 100 && right >= -100 && right <= 100 &&
                 ms >= 1 && ms <= 2000 && !moving && !tracking) {
            if (wheel(1, left) && wheel(2, right)) {
                deadline = millis() + ms;
                moving = true;
            } else { brake(); reply("ERR I2C\n"); }
        } else reply("ERR command\n");
    }
    if (tracking) {
        if (moving && int32_t(millis()-deadline)<0 && int32_t(millis()-nextPing)>=0) {
            sample('M');
            if (points[count-1].mm < 200) deadline=millis();
        }
        if (moving && int32_t(millis()-deadline)>=0) {
            if (brake()) {settling=true; nextPing=millis()+180;}
            else {tracking=false;reply("ERR I2C\n");}
        } else if (settling && int32_t(millis()-nextPing)>=0) doneTrace();
    } else if (moving && int32_t(millis() - deadline) >= 0)
        reply(brake() ? "OK\n" : "ERR I2C\n");
    delay(1);
}
