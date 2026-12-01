#pragma once
#include "rule.hpp"
#include <stddef.h>
inline void step(const uint8_t* a, uint8_t* b, size_t n, uint8_t rule) {
    for (size_t i=0; i<n; ++i)
        b[i]=next_cell(i ? a[i-1] : 0, a[i], i+1<n ? a[i+1] : 0, rule);
}
