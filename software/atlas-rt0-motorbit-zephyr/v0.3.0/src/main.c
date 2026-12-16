// Native Zephyr transport. Only main owns Root. GATT callbacks enqueue whole frames.
#include <zephyr/kernel.h>
#include <zephyr/bluetooth/bluetooth.h>
#include <zephyr/bluetooth/conn.h>
#include <zephyr/bluetooth/gatt.h>
#include <zephyr/bluetooth/hci.h>
#include <zephyr/sys/atomic.h>
#include <string.h>
#include <math.h>
#include "board.h"
#include "settings.h"
#define ID_BYTES BT_UUID_128_ENCODE(0x48c5d828,0xac2a,0x442d,0x97a3,0x0c9822b04979)
#define NUS(n) BT_UUID_DECLARE_128(BT_UUID_128_ENCODE(n,0xb5a3,0xf393,0xe0a9,0xe50e24dcca9e))
static Root robot;
static atomic_t online, epoch, abort_link, state, indicating;
static struct bt_conn *peer;
K_MUTEX_DEFINE(peer_lock);

typedef struct {
    atomic_val_t session;
    Packet packet;
} Frame;
K_MSGQ_DEFINE(rx, sizeof(Frame), 32, 4);
K_MSGQ_DEFINE(tx, sizeof(Frame), 64, 4);

static ssize_t receive(struct bt_conn*c, const struct bt_gatt_attr*a, const void*buf, uint16_t len, uint16_t offset, uint8_t flags) {
    ARG_UNUSED(c);
    ARG_UNUSED(a);
    ARG_UNUSED(flags);
    if (offset||len!=20)return BT_GATT_ERR(BT_ATT_ERR_INVALID_ATTRIBUTE_LEN);
    Frame f = {.session = atomic_get(&epoch)};
    memcpy(f.packet.b, buf, 20);
    if (k_msgq_put(&rx, &f, K_NO_WAIT)) {
        atomic_set(&abort_link, 1);
        return BT_GATT_ERR(BT_ATT_ERR_INSUFFICIENT_RESOURCES);
    }
    return len;
}

static ssize_t read_info(struct bt_conn*c, const struct bt_gatt_attr*a, void*buf, uint16_t len, uint16_t off) {
    uint16_t v = atomic_get(&state);
    uint8_t bytes[2] = {v>>8, v};
    const char *s = a->user_data;
    return bt_gatt_attr_read(c, a, buf, len, off, s?(const void*)s:(const void*)bytes, s?strlen(s):2);
}
#define INFO(n,v) BT_GATT_CHARACTERISTIC(BT_UUID_DECLARE_16(n),BT_GATT_CHRC_READ,BT_GATT_PERM_READ,read_info,NULL,v)
BT_GATT_SERVICE_DEFINE(identity, BT_GATT_PRIMARY_SERVICE(BT_UUID_DECLARE_128(ID_BYTES)));
BT_GATT_SERVICE_DEFINE(info_service, BT_GATT_PRIMARY_SERVICE(BT_UUID_DECLARE_16(0x180a)),
INFO(0x2a25,"ATLAS0000001"),INFO(0x2a26,"2.7"),INFO(0x2a27,"1.0"),INFO(0x2a29,"ATLAS"),INFO(0x8bb6,NULL));
BT_GATT_SERVICE_DEFINE(uart_service, BT_GATT_PRIMARY_SERVICE(NUS(0x6e400001)),
BT_GATT_CHARACTERISTIC(NUS(0x6e400002), BT_GATT_CHRC_WRITE|BT_GATT_CHRC_WRITE_WITHOUT_RESP, BT_GATT_PERM_WRITE, NULL, receive, NULL),
BT_GATT_CHARACTERISTIC(NUS(0x6e400003), BT_GATT_CHRC_NOTIFY|BT_GATT_CHRC_INDICATE, BT_GATT_PERM_NONE, NULL, NULL, NULL),
BT_GATT_CCC(NULL, BT_GATT_PERM_READ|BT_GATT_PERM_WRITE));

static int advertise(void) {
    const struct bt_data ad[] = {BT_DATA_BYTES(BT_DATA_FLAGS, 0x06), BT_DATA_BYTES(BT_DATA_UUID128_ALL, ID_BYTES),
        BT_DATA_BYTES(BT_DATA_MANUFACTURER_DATA, 0, 6, 'R', 'T', '0')
    };
    uint16_t v = atomic_get(&state);
    uint8_t status[] = {0xb6, 0x8b, v>>8, v};
    const struct bt_data sd[] = {BT_DATA(BT_DATA_NAME_COMPLETE, robot.name, strlen(robot.name)), BT_DATA(BT_DATA_SVC_DATA16, status, sizeof status)};
    return bt_le_adv_start(BT_LE_ADV_PARAM(BT_LE_ADV_OPT_CONN, 0x0030, 0x0060, NULL), ad, ARRAY_SIZE(ad), sd, ARRAY_SIZE(sd));
}

static void connected(struct bt_conn*c, uint8_t err) {
    if (err) {
        atomic_inc(&epoch);
        return;
    }
    k_mutex_lock(&peer_lock, K_FOREVER);
    peer = bt_conn_ref(c);
    atomic_set(&online, 1);
    atomic_inc(&epoch);
    k_mutex_unlock(&peer_lock);
}

static void disconnected(struct bt_conn*c, uint8_t reason) {
    ARG_UNUSED(c);
    ARG_UNUSED(reason);
    atomic_set(&online, 0);
    atomic_inc(&epoch);
    k_mutex_lock(&peer_lock, K_FOREVER);
    if (peer)bt_conn_unref(peer);
    peer = NULL;
    k_mutex_unlock(&peer_lock);
}
BT_CONN_CB_DEFINE(callbacks) = {.connected = connected, .disconnected = disconnected};

static void abort_session(void) {
    atomic_set(&abort_link, 1);
}

// Session tags prevent an old reply from being delivered after reconnect.
static void queue_packet(const Packet*p) {
    Frame fr = {.session = atomic_get(&epoch), .packet = *p};
    if (k_msgq_put(&tx, &fr, K_NO_WAIT))abort_session();
}

static void released(struct bt_gatt_indicate_params*p) {
    ARG_UNUSED(p);
    atomic_clear(&indicating);
}

static void confirmed(struct bt_conn*c, struct bt_gatt_indicate_params*p, uint8_t err) {
    ARG_UNUSED(c);
    ARG_UNUSED(p);
    if (err)abort_session();
}

// BLE may block on buffer allocation. Keep it outside the motor thread.
static void transmit(void*a, void*b, void*c) {
    ARG_UNUSED(a);
    ARG_UNUSED(b);
    ARG_UNUSED(c);
    static Packet held;
    static struct bt_gatt_indicate_params ip;
    const struct bt_gatt_attr *attr = &uart_service.attrs[4];
    for (;;) {
        Frame fr;
        if (k_msgq_get(&tx, &fr, K_MSEC(20)))continue;
        Packet p = fr.packet;
        atomic_val_t generation = fr.session;
        uint32_t start = k_uptime_get_32();
        while (atomic_get(&online)&&generation==atomic_get(&epoch)) {
            k_mutex_lock(&peer_lock, K_FOREVER);
            struct bt_conn*conn = peer?bt_conn_ref(peer):NULL;
            k_mutex_unlock(&peer_lock);
            if (!conn)break;
            if (generation!=atomic_get(&epoch)) {
                bt_conn_unref(conn);
                break;
            }
            int err = -1;
            if (bt_gatt_is_subscribed(conn, attr, BT_GATT_CCC_NOTIFY))err = bt_gatt_notify(conn, attr, p.b, 20);
            else if (bt_gatt_is_subscribed(conn, attr, BT_GATT_CCC_INDICATE)&&atomic_cas(&indicating, 0, 1)) {
                held = p;
                ip = (struct bt_gatt_indicate_params){.attr = attr, .data = held.b, .len = 20, .func = confirmed, .destroy = released};
                err = bt_gatt_indicate(conn, &ip);
                if (err)atomic_clear(&indicating);
            }
            bt_conn_unref(conn);
            if (!err)break;
            if (k_uptime_get_32()-start>3000) {
                abort_session();
                break;
            }
            k_msleep(5);
        }
    }
}
K_THREAD_DEFINE(sender, 3072, transmit, NULL, NULL, NULL, 5, 0, 0);

// For a calibrated 90 degree turn, retain its reply until the motors coast to rest.
// One bounded correction is permitted. No correction on loss of trustworthy data.
static Field base;
static Packet delayed;
static bool checking, corrected, watching, settling;
static uint32_t stopped_at, quiet_since;
static float requested;

static void output(const Packet*p) {
    if (COMPASS&&!BENCH&&p->b[0]==1&&p->b[1]==8&&robot.armed&&!robot.s.stop&&!robot.s.bump) {
        delayed = *p;
        settling = true;
        stopped_at = robot.now;
        return;
    }
    if (watching&&p->b[0]==1&&p->b[1]==12&&robot.armed&&!robot.s.stop&&!robot.s.bump) {
        delayed = *p;
        checking = true;
        stopped_at = robot.now;
        watching = false;
    }
    else queue_packet(p);
}

static void verify_turn(Field f, uint32_t now) {
    if (!checking||now-stopped_at<300)return;
    checking = false;
    float actual;
    if (robot.armed&&f.stamp-stopped_at<=600&&f.stamp-stopped_at>=200&&angle_between(base, f, &actual)) {
        float error = requested-actual;
        printk("turn measured=%d error=%d decidegrees\n",(int)(actual*10),(int)(error*10));
        if (!corrected&&fabsf(error)>4&&fabsf(error)<20) {
            corrected = true;
            watching = true;
            Packet q = {{1, 12, delayed.b[2]}};
            put32(q.b+3, (int32_t)lroundf(error*10));
            q.b[19] = root_crc(q.b, 19);
            root_receive(&robot, &q, now);
            return;
        }
        if (fabsf(error)<20) {
            robot.heading+=(error+(corrected?((float)be32(robot.move_req.b+3)/10):0))*0.01745329252f;
            int h = lroundf(robot.heading*572.957795f);
            put16(delayed.b+15, (h%3600+3600)%3600);
            delayed.b[19] = root_crc(delayed.b, 19);
        }
    }
    else printk("turn compass rejected, using model\n");
    queue_packet(&delayed);
}

// A fresh connection resets pose. Physical movement requires a new A press.
int main(void) {
    int rc = board_start();
    if (rc) {
        printk("Board failure %d\n",rc);
        return rc;
    }
    root_init(&robot, (HAL){output, drive, tone, pen, led, abort_session}, TRACK_MM, LEFT_MM_PER_EDGE, RIGHT_MM_PER_EDGE, ENCODERS&&!BENCH);
    atomic_set(&state, BENCH?100:0);
    rc = bt_enable(NULL);
    if (rc)return rc;
    bool advertising = false, prev_a = false;
    atomic_val_t seen = -1;
    uint32_t next_adv = 0;
    printk("ATLAS-RT0 bench=%d encoders=%d compass=%d\n",BENCH,ENCODERS,COMPASS);
    for (;;) {
        uint32_t now = k_uptime_get_32();
        atomic_val_t session = atomic_get(&epoch);
        Sensors s;
        Field f;
        int32_t l, r;
        bool arm;
        snapshot(&s, &f, &l, &r, &arm);
        if (session!=seen) {
            seen = session;
            settling = checking = watching = false;
            k_msgq_purge(&tx);
            advertising = false;
            root_connect(&robot, atomic_get(&online), now);
            prev_a = arm;
            if (BENCH)root_arm(&robot, true);
            printk("session %d connected=%d\n",(int)seen,robot.connected);
        }
        if (!robot.connected&&!advertising&&(int32_t)(now-next_adv)>=0) {
            rc = advertise();
            advertising = rc==0;
            next_adv = now+500;
            if(rc)printk("advertise rc=%d\n",rc);
        }
        if (arm&&!prev_a&&robot.connected&&!s.bump) {
            root_arm(&robot, true);
            printk("ARMED\n");
        }
        prev_a = arm;
        if (s.stop||s.bump||atomic_get(&abort_link)) {
            settling = checking = watching = false;
            k_msgq_purge(&rx);
            root_arm(&robot, false);
        }
        if (robot.speed[0]||robot.speed[1])quiet_since = now;
        root_tick(&robot, now, l, r, &s);
        atomic_set(&state, ((s.bump>>2|((s.touch&0xc0)>>6)|((s.touch&0x30)>>2))<<8)|(s.battery_ok?s.pct:0));
        if (settling&&now-stopped_at>=300) {
            settling = false;
            queue_packet(&delayed);
        }
        verify_turn(f, now);
        Frame fr;
        for (int i = 0;i<8&&!s.stop&&!atomic_get(&abort_link)&&!k_msgq_get(&rx, &fr, K_NO_WAIT);i++) {
            if (fr.session!=seen||!atomic_get(&online))continue;
            Packet *p = &fr.packet;
            if (root_crc(p->b, 19)!=p->b[19])continue;
            if (p->b[0]==0&&(p->b[1]==3||p->b[1]==6))settling = checking = watching = false;
            if (p->b[0]==1&&p->b[1]!=16) {
                if (checking||settling) {
                    settling = false;
                    queue_packet(&delayed);
                    checking = false;
                }
                watching = false;
                if (COMPASS&&!BENCH&&p->b[1]==12&&fabsf((float)be32(p->b+3))==900&&f.valid&&!robot.motion&&now-quiet_since>=200) {
                    base = f;
                    requested = be32(p->b+3)/10.f;
                    corrected = false;
                    watching = true;
                }
            }
            bool ok = root_receive(&robot, p, now);
            printk("RX %u/%u id=%u accepted=%d\n",p->b[0],p->b[1],p->b[2],ok);
        }
        if (atomic_set(&abort_link, 0)) {
            settling = watching = checking = false;
            root_connect(&robot, false, now);
            k_msgq_purge(&rx);
            k_mutex_lock(&peer_lock, K_FOREVER);
            if (peer)bt_conn_disconnect(peer, BT_HCI_ERR_REMOTE_USER_TERM_CONN);
            k_mutex_unlock(&peer_lock);
        }
        k_msleep(10);
    }
}
