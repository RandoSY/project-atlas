#pragma once
#define BENCH 1  // 1 suppresses motor and servo outputs. 0 requires A to arm.
#define TRACK_MM 120.0f
#define LEFT_TRIM 1.0f
#define RIGHT_TRIM 1.0f
#define TURN_TRIM 1.0f
#define LEFT_FORWARD 0
#define RIGHT_FORWARD 1
#define ENCODERS 0
#define LEFT_MM_PER_EDGE 1.0f
#define RIGHT_MM_PER_EDGE 1.0f
#define SONAR 0
#define BUMPERS 0
#define LIGHTS 0
#define TOUCH 0
#define PEN 0
#define COMPASS 0 // set only after calibrating on assembled robot
#define MAG_X_OFFSET 0.0f
#define MAG_Z_OFFSET 0.0f
#define MAG_SIGN 1.0f
#define MAG_Z_SCALE 1.0f
// Optional INA219 bus-voltage monitor on the external bus at 0x40.
// Enter the measured endpoints for your own battery before enabling it.
#define BATTERY 0
#define EMPTY_MV 0
#define FULL_MV 0
#if BATTERY && (FULL_MV <= EMPTY_MV || EMPTY_MV <= 0)
#error Set valid battery endpoints before enabling battery estimation
#endif
