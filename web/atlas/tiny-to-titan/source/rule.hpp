#pragma once
#include <stdint.h>
#ifdef __CUDACC__
#define BOTH __host__ __device__
#else
#define BOTH
#endif
// Inputs must be 0 or 1. All architectures use this exact function.
BOTH inline uint8_t next_cell(uint8_t l, uint8_t c, uint8_t r, uint8_t rule) {
    return (rule >> ((l << 2) | (c << 1) | r)) & 1u;
}
