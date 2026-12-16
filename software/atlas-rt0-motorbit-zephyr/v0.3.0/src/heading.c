#include "heading.h"
#include "settings.h"
#include <math.h>

// Upright board, X and Z horizontal. Angles positive clockwise after sign calibration.
bool angle_between(Field a, Field b, float *cw) {
    float m = hypotf(a.x, a.z), n = hypotf(b.x, b.z);
    if (!a.valid||!b.valid||!isfinite(m+n)||m<3||m>85||fabsf(n-m)>0.18f*m||
    fabsf(a.gravity-1000)>65||fabsf(b.gravity-1000)>65)return false;
    *cw = MAG_SIGN*atan2f(a.x*b.z-a.z*b.x, a.x*b.x+a.z*b.z)*57.2957795f;
    return isfinite(*cw);
}
