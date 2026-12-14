/* ATLAS Open Motion - independently implemented protocol, MIT.
 * Portable core: no MCU register access, no allocation, no floating point.
 * All functions must be serialized by caller (ISR/main critical section).
 * NOT approved for REKA:BIT hardware until the board mapping is verified.
 */
#ifndef ATLAS_MOTION_H
#define ATLAS_MOTION_H
#include <stdint.h>
#define OM_ADDR 0x08u
#define OM_REV 0xA1u /* private preview identifier, NOT Cytron revision */
#define OM_ID 0xA7u
#define OM_FAULT_POWER 1u
#define OM_FAULT_WATCHDOG 2u
#define OM_FAULT_ENCODER 4u
#define OM_FAULT_COMMAND 8u
#define OM_FAULT_TIMING 16u
#define OM_FAULT_STALL 32u
#define OM_MODE_OFF 0u
#define OM_MODE_OPEN 1u
#define OM_MODE_VELOCITY 2u
/* 20 ms control interval. Velocity units = counts / 20 ms, signed.
 * Kp/Ki are unsigned Q4.4; integral is output-scaled, clamped.
 * Counts are modulo 2^32; signed presentation is two's complement.
 */
typedef struct {
 uint8_t legacy[16];          /* 00..0F: host-visible command/status */
 uint32_t count[2], previous[2], snapshot_count[2];
 int16_t velocity[2], snapshot_velocity[2], target[2];
 int16_t integral[2], drive[2]; /* applied signed PWM, -255..255 */
 uint8_t staged[4], gains[4], ab[2], bad[2], stall[2];
 uint8_t mode, fault, enc_enabled, watchdog, age, phase, ready;
 uint8_t ptr, expect_index, pending_mode, snapshot_status;
} om_t;
void om_init(om_t *m, uint8_t ab0, uint8_t ab1);
void om_power(om_t *m,uint8_t vin10,uint8_t on,uint8_t low,uint8_t over);
void om_encoder(om_t *m,uint8_t wheel,uint8_t ab);
void om_tick20(om_t *m);
void om_trip(om_t *m,uint8_t fault);
void om_write(om_t *m,uint8_t reg,uint8_t data);
uint8_t om_read(const om_t *m,uint8_t reg);
void om_rx_start(om_t *m);
void om_rx_byte(om_t *m,uint8_t data);
uint8_t om_tx_byte(om_t *m);
uint16_t om_servo_us(const om_t *m,uint8_t channel);
#endif
