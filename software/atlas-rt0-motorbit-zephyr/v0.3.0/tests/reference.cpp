// Replay the identical square on the archived ESP32-C3 C++ engine.
#include "RootEngine.h"
#include <cassert>
#include <cstdio>

struct Capture: atlas::Output {
    atlas::Packet last;
    int count = 0;
    void send(const atlas::Packet&p) override {
        last = p;
        count++;
    }
    void log(const char*) override {
    }
    void led(uint8_t, uint8_t, uint8_t, uint8_t) override {
    }
    void renamed(const char*) override {
    }
    void disconnect() override {
    }
};

int main() {
    Capture out;
    atlas::RootEngine e(out);
    e.reset(0);
    unsigned now = 0;
    for (int i = 0;i<8;i++) {
        atlas::Packet q(1, i%2?12:8, i+4);
        q.put32(3, i%2?900:100);
        q.seal();
        assert(e.receive(q.b, 20, now));
        for (int j = 0;j<300&&out.count==i;j++) {
            now+=10;
            e.tick(now);
        }
        auto &p = out.last;
        assert(p.valid()&&out.count==i+1);
        printf("ID %d cmd %d x %d y %d heading %d\n",p.b[2],p.b[1],p.i32(7),p.i32(11),p.u16(15));
    }
}
