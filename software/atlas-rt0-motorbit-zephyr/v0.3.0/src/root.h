#ifndef ATLAS_ROOT_H
#define ATLAS_ROOT_H
#include <stdint.h>
#include <stdbool.h>
#include <stddef.h>

typedef struct {
    uint8_t b[20];
} Packet;

typedef struct {
    uint8_t bump, touch;
    bool bump_ok, touch_ok, light_ok, battery_ok, accel_ok, stop, range_ok;
    uint16_t light[2], mv, range_mm;
    uint8_t pct;
    int16_t accel[3];
} Sensors;

typedef struct {
    void (*send)(const Packet*);
    void (*motors)(float, float);
    /* signed duty [-1, 1] */
    void (*tone)(unsigned, unsigned);
    /* Hz, volume [0, 255] */
    void (*marker)(uint8_t);
    void (*led)(uint8_t, uint8_t, uint8_t, uint8_t);
    void (*disconnect)(void);
} HAL;

typedef struct {
    HAL hal;
    Sensors s;
    char name[17];
    uint8_t events[16], eid;
    bool connected, measured, armed, motion, sound, pending_sweep, pen_busy;
    uint8_t pen, led_state, led_rgb[3], gravity_mode;
    uint16_t gravity_amount;
    uint32_t now, last, started, limit, last_move, stall_since[2], sound_start, sound_end, pen_end;
    float wheelbase, mm_per_count[2], x, y, heading, total[2], goal[2], speed[2], duty[2], integral[2];
    Packet move_req, sound_req, pen_req, sweep_req;
    uint32_t f0, f1;
    uint16_t sound_duration;
    uint8_t volume, attack, release, mod, modrate;
    uint8_t prev_bump, prev_touch, prev_light, prev_pct;
    bool prev_stop;
    unsigned invalid, unsupported;
} Root;
uint8_t root_crc(const uint8_t*, size_t);
uint16_t be16(const uint8_t*);
int32_t be32(const uint8_t*);
void put16(uint8_t*, uint16_t);
void put32(uint8_t*, uint32_t);
void root_init(Root*, HAL, float, float, float, bool);
void root_connect(Root*, bool, uint32_t);
void root_arm(Root*, bool);
void root_tick(Root*, uint32_t, int32_t, int32_t, const Sensors*);
bool root_receive(Root*, const Packet*, uint32_t);
#endif
