// Runs the same eight commands as the IDE loop, waiting for each matching ID.
#include <assert.h>
#include <stdio.h>
#include <math.h>
#include <string.h>
#include "root.h"
#include "heading.h"
static Root r;
static Packet reply;
static int replies;
static float left, right;

static void out(const Packet*p) {
    assert(root_crc(p->b, 19)==p->b[19]);
    reply = *p;
    replies++;
}

static void motor(float a, float b) {
    left = a;
    right = b;
}

static void sound(unsigned a, unsigned b) {
    (void)a;
    (void)b;
}

static void marker(uint8_t a) {
    (void)a;
}

static void rgb(uint8_t a, uint8_t b, uint8_t c, uint8_t d) {
    (void)a;
    (void)b;
    (void)c;
    (void)d;
}

static void disconnect(void) {
}

static bool command(int dev, int cmd, int id, int value) {
    Packet p = {{dev, cmd, id}};
    put32(p.b+3, value);
    p.b[19] = root_crc(p.b, 19);
    return root_receive(&r, &p, r.now);
}

int main(void) {
    Sensors s = {0};
    root_init(&r, (HAL){out, motor, sound, marker, rgb, disconnect}, 120, 1, 1, false);
    root_connect(&r, true, 0);
    assert(!command(1, 8, 0, 100));
    root_arm(&r, true);
    assert(root_crc((const uint8_t*)"123456789",9)==0xf4);
    assert(command(0, 0, 1, (int32_t)0xa5000000)&&reply.b[8]==1&&reply.b[11]==3);
    assert(command(0,14,2,0)&&!memcmp(reply.b+3,"ATLAS0000001",12));
    assert(command(0,15,3,0)&&!memcmp(reply.b+3,"RT00020",7));
    Packet bad = {{1, 8, 3}};
    bad.b[19] = root_crc(bad.b, 19)^1;
    assert(!root_receive(&r, &bad, 0));
    int gold[8][3] = {{0, 100, 900}, {0, 100, 0}, {100, 100, 0}, {100, 100, 2700}, {100, 0, 2700}, {100, 0, 1800}, {0, 0, 1800}, {0, 0, 900}};
    for (int i = 0;i<8;i++) {
        int n = replies, c = i%2?12:8;
        assert(command(1, c, i+4, i%2?900:100));
        assert(n==replies);
        for (int j = 0;j<300&&n==replies;j++)root_tick(&r, r.now+10, 0, 0, &s);
        assert(replies==n+1&&reply.b[1]==c&&reply.b[2]==i+4);
        int x = be32(reply.b+7), y = be32(reply.b+11), h = be16(reply.b+15);
        printf("ID %d cmd %d x %d y %d heading %d\n",i+4,c,x,y,h);
        assert(x==gold[i][0]&&y==gold[i][1]&&h==gold[i][2]);
        assert(!left&&!right);
    }
    assert(command(1, 8, 22, 100));
    root_tick(&r, r.now+10, 0, 0, &s);
    assert(left>0&&right>0);
    s.stop = true;
    root_tick(&r, r.now+10, 0, 0, &s);
    assert(!left&&!right&&!r.armed);
    s.stop = false;
    root_arm(&r, true);
    s.range_ok = true;
    s.range_mm = 50;
    assert(command(1, 8, 23, 100));
    root_tick(&r, r.now+10, 0, 0, &s);
    assert(!left&&!right);
    float cw;
    Field a = {30, 0, 1000, 0, true}, b = {0, 30, 1000, 0, true};
    assert(angle_between(a, b, &cw)&&fabsf(cw-90)<0.01f);
    b.z = 65;
    assert(!angle_between(a, b, &cw));
    root_connect(&r, false, r.now);
    assert(!r.armed&&!left&&!right);
    puts("PASS portable engine, square, interlocks, compass math");
}
