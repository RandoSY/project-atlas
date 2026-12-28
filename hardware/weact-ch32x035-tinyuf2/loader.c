#ifndef HOST_TEST
#include "ch32x035.h"
#include "tusb.h"
#else
#include "mock.h"
#endif
#include "uf2.h"
#define START BOARD_FLASH_APP_START
#define END 0xf700u
#define PTR(a) ((const uint8_t *)(FLASH_BASE+(a)))
#define MARK 0x41544c53
typedef struct {uint32_t magic, size, crc, check;} Record;
static Record rec;
static bool good;
static uint32_t crc32(const uint8_t *p,uint32_t n){
 uint32_t c=~0u;
 while(n--){
  c^=*p++;
  for(int i=0;i<8;i++)c=(c>>1)^((0-(c&1))&0xedb88320);
 }
 return ~c;
}
static bool valid(void){
 const Record *r=(const Record*)PTR(END);
 return r->magic==MARK && r->size && r->size<=END-START && !(r->size%256)
   && r->check==~r->size && crc32(PTR(START),r->size)==r->crc;
}
static bool erase(uint32_t a){
 return FLASH_ROM_ERASE(FLASH_BASE+a,256)==FLASH_COMPLETE;
}
static bool program(uint32_t a,const void *p){
 uint32_t buf[64];
 memcpy(buf,p,256);
 return FLASH_ROM_WRITE(FLASH_BASE+a,buf,256)==FLASH_COMPLETE && !memcmp(PTR(a),p,256);
}
// Private ATLAS UF2 profile carries the padded image CRC after each payload.
bool accept_block(UF2_Block const *b){
 uint32_t c;
 memcpy(&c,b->data+256,4);
 if(b->flags!=UF2_FLAG_FAMILYID || b->payloadSize!=256 || !b->numBlocks ||
    b->numBlocks>(END-START)/256 || b->blockNo>=b->numBlocks ||
    b->targetAddr!=START+256*b->blockNo)return false;
 if(!rec.magic){
  if(!erase(END) || *(const volatile uint32_t*)PTR(END)!=0xffffffff)return false;
  rec=(Record){MARK,b->numBlocks*256,c,~(b->numBlocks*256)};
 }
 return rec.size==256*b->numBlocks && rec.crc==c;
}
uint32_t board_flash_size(void){return valid()?((const Record*)PTR(END))->size:END-START;}
void board_flash_read(uint32_t a,void *p,uint32_t n){memcpy(p,PTR(a),n);}
bool board_flash_write(uint32_t a,const void *p,uint32_t n){
 return a>=START && a<END && !(a%256) && n==256 && erase(a) && program(a,p);
}
void board_flash_flush(void){
 uint32_t page[64]={0};
 memcpy(page,&rec,sizeof rec);
 good=crc32(PTR(START),rec.size)==rec.crc && program(END,page) && valid();
}
bool board_flash_ok(void){return good;}
void indicator_set(uint32_t s){(void)s;}
#ifndef HOST_TEST
uint8_t board_usb_get_serial(uint8_t id[16]){memcpy(id,(void*)0x1ffff7e8,12);return 12;}
void board_dfu_complete(void){
 if(good){tud_disconnect(); for(volatile unsigned i=0;i<800000;i++){} NVIC_SystemReset();}
}
int main(void){
 RCC_APB2PeriphClockCmd(RCC_APB2Periph_GPIOA,ENABLE);
 GPIO_InitTypeDef pin={.GPIO_Pin=GPIO_Pin_1,.GPIO_Mode=GPIO_Mode_IPU};
 GPIO_Init(GPIOA,&pin);
 for(volatile int i=0;i<5000;i++){}
 if(GPIO_ReadInputDataBit(GPIOA,GPIO_Pin_1) && valid()){
  __disable_irq();
  __asm__ volatile("li t0,0x6000; jr t0");
 }
 board_init(); uf2_init(); tusb_init();
 for(;;)tud_task();
}
#endif
uint32_t image_crc(void){return ((const Record*)PTR(END))->crc;}
