#pragma once
// Common ATLAS BLE transport for nRF52833 Arduino chassis adapters.
#include <NimBLEDevice.h>
#include <atomic>
#include <cstring>
static const char SERVICE[] = "a71a5001-c006-4210-a00a-000000000001";
static const char RX[]      = "a71a5002-c006-4210-a00a-000000000001";
static const char TX[]      = "a71a5003-c006-4210-a00a-000000000001";
static NimBLECharacteristic* replies;
static char commandBuffer[22];
// Only the BLE host callback writes a command, and only loop() consumes it.
static std::atomic<bool> ready(false), linkLost(false);
static std::atomic<uint16_t> peer(BLE_HS_CONN_HANDLE_NONE);
static void reply(const char* message) {
    const auto handle = peer.load();
    if (handle != BLE_HS_CONN_HANDLE_NONE)
        replies->notify(reinterpret_cast<const uint8_t*>(message), strlen(message), handle);
}

class Connections : public NimBLEServerCallbacks {
    void onConnect(NimBLEServer*, NimBLEConnInfo& info) override {
        peer.store(info.getConnHandle());
    }
    void onDisconnect(NimBLEServer*, NimBLEConnInfo&, int) override {
        peer.store(BLE_HS_CONN_HANDLE_NONE);
        linkLost.store(true);
    }
};
class Commands : public NimBLECharacteristicCallbacks {
    void onWrite(NimBLECharacteristic* c, NimBLEConnInfo&) override {
        const auto value = c->getValue();
        if (ready.load() || value.size() >= sizeof(commandBuffer)) {
            reply("ERR busy\n");
            return;
        }
        memcpy(commandBuffer, value.data(), value.size());
        commandBuffer[value.size()] = 0;
        ready.store(true);
    }
};
static Connections connections;
static Commands commands;


static void beginAtlasBLE(const char* name) {
    NimBLEDevice::init(name);
    auto* server = NimBLEDevice::createServer();
    server->setCallbacks(&connections);
    auto* service = server->createService(SERVICE);
    service->createCharacteristic(RX, NIMBLE_PROPERTY::WRITE)->setCallbacks(&commands);
    replies = service->createCharacteristic(TX, NIMBLE_PROPERTY::NOTIFY);
    service->start();
    auto* adv = NimBLEDevice::getAdvertising();
    adv->addServiceUUID(SERVICE);
    adv->setName(name);
    adv->enableScanResponse(true);
    adv->start();
}
