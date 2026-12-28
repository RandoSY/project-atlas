#include <stdint.h>
#include <assert.h>
#include <string.h>
#include <stdio.h>
static uint32_t flash[0xf800/4];
#define FLASH_BASE ((uintptr_t)flash)
#define FLASH_COMPLETE 0
static int FLASH_ROM_ERASE(uintptr_t a,unsigned n){
 assert(a>=FLASH_BASE+0x6000 && a<=FLASH_BASE+0xf700 && n==256);
 memset((void*)a,255,n);return 0;
}
static int FLASH_ROM_WRITE(uintptr_t a,uint32_t *p,unsigned n){
 assert(a>=FLASH_BASE+0x6000 && a<=FLASH_BASE+0xf700 && n==256);
 memcpy((void*)a,p,n);return 0;
}
