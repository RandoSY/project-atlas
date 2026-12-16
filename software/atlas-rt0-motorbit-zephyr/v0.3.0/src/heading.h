#pragma once
#include <stdbool.h>
#include <stdint.h>

typedef struct {
    float x, z, gravity;
    uint32_t stamp;
    bool valid;
} Field;
bool angle_between(Field a, Field b, float *cw);
