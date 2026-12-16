#pragma once
#include "root.h"
#include "heading.h"
int board_start(void);
void snapshot(Sensors*, Field*, int32_t*, int32_t*, bool*);
void drive(float, float);
void tone(unsigned, unsigned);
void pen(uint8_t);
void led(uint8_t, uint8_t, uint8_t, uint8_t);
