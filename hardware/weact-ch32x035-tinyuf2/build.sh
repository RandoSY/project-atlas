#!/usr/bin/env bash
set -eu
P=${CROSS:-riscv-none-elf-}
S=../ch32x035/EVT/EXAM/SRC
T=../tinyusb/src
B=../tinyusb/hw/bsp/ch32x035
U=../tinyuf2/src
mkdir -p obj
sed '/if (bl->familyID == BOARD_UF2_FAMILY_ID) {/a\    extern bool accept_block(UF2_Block const*); if (!accept_block(bl)) { state->aborted=true; return UF2_WRITE_FAILED; }' $U/ghostfat.c > obj/fat.c
grep -q accept_block obj/fat.c
sed -i '/board_flash_read(addr, bl->data, bl->payloadSize);/a\        extern uint32_t image_crc(void); uint32_t c=image_crc(); memcpy(bl->data+256,&c,4);' obj/fat.c
for name in loader meter; do
 if [ "$name" = loader ]; then
 b=1; base=0x0000; length=24K; extra="obj/fat.c $U/msc.c $U/usb_descriptors.c $T/class/msc/msc_device.c"
 else
 b=0; base=0x6000; length=0x9700; extra="$T/class/cdc/cdc_device.c"
 fi
 sed "s/0x00000000, LENGTH = __flash_size/$base, LENGTH = $length/" $B/linker/ch32x035.ld >obj/$name.ld
 ${P}gcc -march=rv32imac_zicsr_zifencei -mabi=ilp32 -Os -flto -ffunction-sections -fdata-sections -fno-strict-aliasing -nostdlib -Wl,--gc-sections -Tobj/$name.ld -DBOOT=$b -I. -I$S/Core -I$S/Peripheral/inc -I$T -I$B -I$B/boards/weact_ch32x035_core_board -I../tinyusb/hw -I$U \
 $name.c $extra $B/{family,system_ch32x035}.c $S/Startup/startup_ch32x035.S $S/Core/core_riscv.c $S/Peripheral/src/ch32x035_{flash,adc,gpio,rcc,misc}.c $T/{tusb,common/tusb_fifo,device/usbd,portable/wch/usbfs/dcd_wch_usbfs}.c -lc -lgcc -o obj/$name.elf
 ${P}size obj/$name.elf
 ${P}objcopy -O binary obj/$name.elf $name.bin
done
python3 pack.py
