#pragma once
// Bench emulator only. No motor output pins exist in this prototype.
#define ATLAS_LED_PIN 8          // Common C3 SuperMini blue LED. Set -1 if absent.
#define ATLAS_LED_ACTIVE_LOW 1
#define ATLAS_BUTTON_PIN 9       // BOOT button: press while running to stop project.
#define ATLAS_DEFAULT_NAME "ATLAS-RT0"
// Compatibility persona, NOT the ATLAS firmware release number (0.1.0).
#define ROOT_FW_MAJOR 2
#define ROOT_FW_MINOR 7
#define ROOT_PROTOCOL_MAJOR 1
#define ROOT_PROTOCOL_MINOR 3

