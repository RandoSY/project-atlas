// All physical I/O lives here. The control loop never waits for I2C or an echo.
#include <zephyr/kernel.h>
#include <zephyr/drivers/gpio.h>
#include <zephyr/drivers/i2c.h>
#include <zephyr/drivers/pwm.h>
#include <zephyr/drivers/sensor.h>
#include <zephyr/sys/atomic.h>
#include <math.h>
#include "settings.h"
#include "board.h"
#define DEV(x) DEVICE_DT_GET(DT_NODELABEL(x))
static const struct device *g = DEV(gpio0), *g1 = DEV(gpio1), *bus = DEV(i2c1);
static const struct device *acc = DEVICE_DT_GET(DT_ALIAS(accel0));
static const struct device *mag = DEVICE_DT_GET(DT_ALIAS(magn0));
static struct k_spinlock lock;
static Sensors latest;
static Field field;
static atomic_t count[2], echo_us, echo_start, waiting;
static struct gpio_callback edge;
static uint8_t pattern;
static bool lit;
static int last_dir[2] = {-1, -1};
static bool fault;

// Change polarity only after dropping PWM. The next control pass restores duty.
void drive(float l, float r) {
    float trim = (l*r<0)?TURN_TRIM:1;
    float v[2] = {l*LEFT_TRIM*trim, r*RIGHT_TRIM*trim};
    int pins[2] = {10, 12}, forward[2] = {LEFT_FORWARD, RIGHT_FORWARD};
    for (int i = 0;i<2;i++) {
        int dir = v[i]>=0?forward[i]:!forward[i];
        unsigned pulse = BENCH||fault?0:(unsigned)(fminf(fabsf(v[i]), 0.80f)*50000);
        if (dir!=last_dir[i]) {
            if (pwm_set(DEV(pwm1), i, 50000, 0, 0)||gpio_pin_set_raw(g, pins[i], dir))fault = true;
            last_dir[i] = dir;
            pulse = 0;
        }
        if (pwm_set(DEV(pwm1), i, 50000, pulse, 0))fault = true;
    }
    if (fault)for (int i = 0;i<2;i++)pwm_set(DEV(pwm1), i, 50000, 0, 0);
}

void tone(unsigned hz, unsigned volume) {
    unsigned period = hz?1000000000U/hz:1000000;
    pwm_set(DEV(pwm2), 0, period, hz?(uint32_t)((uint64_t)period*volume/510):0, 0);
}

void pen(uint8_t down) {
    if (PEN&&!BENCH)pwm_set(DEV(pwm3), 0, 20000000, down?1650000:1200000, 0);
}

void led(uint8_t mode, uint8_t red, uint8_t green, uint8_t blue) {
    pattern = mode;
    lit = red||green||blue;
    printk("LED mode=%u RGB=%u,%u,%u\n",mode,red,green,blue);
}

// Count one A rising edge per cycle. B establishes direction. Echo uses edge time.
static void edges(const struct device *port, struct gpio_callback *cb, uint32_t pins) {
    ARG_UNUSED(port);
    ARG_UNUSED(cb);
    if (ENCODERS&&(pins&BIT(17)))atomic_add(&count[0], gpio_pin_get_raw(g, 1)?1:-1);
    if (ENCODERS&&(pins&BIT(13)))atomic_add(&count[1], gpio_pin_get_raw(g1, 2)?1:-1);
    if (SONAR&&(pins&BIT(11))) {
        uint32_t t = k_cycle_get_32();
        if (gpio_pin_get_raw(g, 11)) {
            if (atomic_cas(&waiting, 1, 2))atomic_set(&echo_start, t);
        }
        else if (atomic_cas(&waiting, 2, 0))atomic_set(&echo_us, k_cyc_to_us_floor32(t-(uint32_t)atomic_get(&echo_start)));
    }
}

static bool vector(const struct device *dev, enum sensor_channel channel, float scale, float out[3]) {
    struct sensor_value xyz[3];
    if (!device_is_ready(dev)||sensor_sample_fetch(dev)||sensor_channel_get(dev, channel, xyz))return false;
    for (int i = 0;i<3;i++)out[i] = sensor_value_to_double(&xyz[i])*scale;
    return true;
}

static int reg8(uint8_t reg, uint8_t value) {
    return i2c_reg_write_byte(bus, 0x5a, reg, value);
}

static bool touch_setup(void) {
    if (reg8(0x5e, 0))return false;
    for (int i = 0;i<4;i++)if (reg8(0x41+2*i, 12)||reg8(0x42+2*i, 6))return false;
    return !reg8(0x5c, 0x10)&&!reg8(0x5d, 0x20)&&!reg8(0x5e, 0x84);
}

// Single bus owner. BH1750 devices convert continuously between reads.
static void sample(void *a, void *b, void *c) {
    ARG_UNUSED(a);
    ARG_UNUSED(b);
    ARG_UNUSED(c);
    Sensors s = {0};
    Field f = {0};
    uint8_t start = 0x10;
    bool touch_ready = TOUCH&&touch_setup();
    if (LIGHTS) {
        i2c_write(bus, &start, 1, 0x23);
        i2c_write(bus, &start, 1, 0x5c);
    }
    uint32_t sonar_at = 0, light_at = 200, report_at = 0;
    for (;;) {
        uint32_t now = k_uptime_get_32();
        float av[3] = {0}, mv[3] = {0};
        s.accel_ok = vector(acc, SENSOR_CHAN_ACCEL_XYZ, 1000.0f/9.80665f, av);
        for (int i = 0;i<3;i++)s.accel[i] = lroundf(av[i]);
        f.valid = vector(mag, SENSOR_CHAN_MAGN_XYZ, 100, mv)&&s.accel_ok;
        f.x = mv[0]-MAG_X_OFFSET;
        f.z = (mv[2]-MAG_Z_OFFSET)*MAG_Z_SCALE;
        f.gravity = hypotf(hypotf(av[0], av[1]), av[2]);
        f.stamp = now;
        if (touch_ready) {
            uint8_t t = 0;
            s.touch_ok = !i2c_reg_read_byte(bus, 0x5a, 0, &t);
            s.touch = 0;
            for (int i = 0;i<4;i++)if (t&BIT(i))s.touch|=0x80>>i;
        }
        if (LIGHTS&&(int32_t)(now-light_at)>=0) {
            light_at = now+200;
            s.light_ok = true;
            for (int i = 0;i<2;i++) {
                uint8_t v[2];
                if (i2c_read(bus, v, 2, i?0x5c:0x23))s.light_ok = false;
                else s.light[i] = MIN(1000, be16(v)*5/6);
            }
        }
        if (SONAR&&(int32_t)(now-sonar_at)>=0) {
            sonar_at = now+80;
            int width = atomic_set(&echo_us, 0);
            s.range_ok = width>=110&&width<=24000;
            s.range_mm = s.range_ok?width*343/2000:0;
            atomic_set(&waiting, 1);
            gpio_pin_set_raw(g1, 5, 1);
            k_busy_wait(12);
            gpio_pin_set_raw(g1, 5, 0);
        }
        // INA219 register 2 stores the bus voltage in 4 mV units.
        // Linear percentage is approximate and depends on pack chemistry.
#if BATTERY
        uint8_t raw[2];
        s.battery_ok = !i2c_burst_read(bus, 0x40, 2, raw, 2);
        if (s.battery_ok) {
            s.mv = (be16(raw) >> 3) * 4;
            s.pct = CLAMP(((int)s.mv - EMPTY_MV) * 100 / (FULL_MV - EMPTY_MV), 0, 100);
        }
#endif
        if (BENCH) {
            s.battery_ok = true;
            s.mv = 4000;
            s.pct = 100;
            if (!LIGHTS) {
                s.light_ok = true;
                s.light[0] = s.light[1] = 500;
            }
        }
        k_spinlock_key_t key = k_spin_lock(&lock);
        latest = s;
        field = f;
        k_spin_unlock(&lock, key);
        if ((int32_t)(now-report_at)>=0) {
            report_at = now+500;
            printk("ms=%u accel_mg=%d,%d,%d mag_uT_x10=%d,%d,%d valid=%d range_mm=%u\n",
            now, s.accel[0], s.accel[1], s.accel[2], (int)(mv[0]*10), (int)(mv[1]*10), (int)(mv[2]*10), f.valid, s.range_mm);
        }
        k_msleep(20);
    }
}
K_THREAD_DEFINE(sampler, 3072, sample, NULL, NULL, NULL, 6, 0, K_FOREVER);

int board_start(void) {
    if (!device_is_ready(g)||!device_is_ready(g1)||!device_is_ready(DEV(pwm1))||
    !device_is_ready(DEV(pwm2))||!device_is_ready(DEV(pwm3))||!device_is_ready(bus))return -1;
    if (gpio_pin_configure(g, 10, GPIO_OUTPUT_LOW)||gpio_pin_configure(g, 12, GPIO_OUTPUT_LOW)||
    gpio_pin_configure(g, 14, GPIO_INPUT|GPIO_PULL_UP)||gpio_pin_configure(g, 23, GPIO_INPUT|GPIO_PULL_UP))return -2;
    // One matrix pixel on row 1 and column 5 serves as the bench LED.
    gpio_pin_configure(g, 21, GPIO_OUTPUT_LOW);
    gpio_pin_configure(g, 30, GPIO_OUTPUT_LOW);
    drive(0, 0);
    if (fault)return -3;
    if (BUMPERS&&(gpio_pin_configure(g, 31, GPIO_INPUT|GPIO_PULL_UP)||gpio_pin_configure(g, 28, GPIO_INPUT|GPIO_PULL_UP)))return -4;
    gpio_init_callback(&edge, edges, BIT(17)|BIT(13)|BIT(11));
    if (gpio_add_callback(g, &edge))return -5;
    if (ENCODERS) {
        if (gpio_pin_configure(g, 1, GPIO_INPUT|GPIO_PULL_UP)||gpio_pin_configure(g1, 2, GPIO_INPUT|GPIO_PULL_UP))return -6;
        for (int i = 13;i<=17;i+=4)if (gpio_pin_configure(g, i, GPIO_INPUT|GPIO_PULL_UP)||gpio_pin_interrupt_configure(g, i, GPIO_INT_EDGE_RISING))return -7;
    }
    if (SONAR&&(gpio_pin_configure(g1, 5, GPIO_OUTPUT_LOW)||gpio_pin_configure(g, 11, GPIO_INPUT)||gpio_pin_interrupt_configure(g, 11, GPIO_INT_EDGE_BOTH)))return -8;
    k_thread_start(sampler);
    return 0;
}

void snapshot(Sensors*s, Field*f, int32_t*l, int32_t*r, bool*arm) {
    k_spinlock_key_t key = k_spin_lock(&lock);
    *s = latest;
    *f = field;
    k_spin_unlock(&lock, key);
    if (k_uptime_get_32()-f->stamp>250) {
        f->valid = false;
        s->range_ok = s->accel_ok = s->light_ok = s->touch_ok = false;
    }
    *l = atomic_set(&count[0], 0);
    *r = atomic_set(&count[1], 0);
    s->stop = fault||gpio_pin_get_raw(g, 23)!=1;
    *arm = !s->stop&&gpio_pin_get_raw(g, 14)==0;
    if (BUMPERS) {
        s->bump_ok = true;
        s->bump = (gpio_pin_get_raw(g, 31)==1?0:128)|(gpio_pin_get_raw(g, 28)==1?0:64);
    }
    gpio_pin_set_raw(g, 21, lit&&pattern&&(pattern==1||(k_uptime_get_32()/250)%2));
}
