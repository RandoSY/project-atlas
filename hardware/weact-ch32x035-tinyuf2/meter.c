#include "ch32x035.h"
#include "ch32x035_adc.h"
#include "tusb.h"
#include "bsp/board_api.h"
static const tusb_desc_device_t dev={
 .bLength=18,.bDescriptorType=TUSB_DESC_DEVICE,.bcdUSB=0x0200,
 .bDeviceClass=0xef,.bDeviceSubClass=2,.bDeviceProtocol=1,
 .bMaxPacketSize0=64,.idVendor=0xcafe,.idProduct=0x4135,
 .bcdDevice=0x0100,.iManufacturer=1,.iProduct=2,.bNumConfigurations=1};
static const uint8_t config[]={
 TUD_CONFIG_DESCRIPTOR(1,2,0,TUD_CONFIG_DESC_LEN+TUD_CDC_DESC_LEN,0,100),
 TUD_CDC_DESCRIPTOR(0,0,0x81,8,0x02,0x82,64)};
uint8_t const *tud_descriptor_device_cb(void){return (const uint8_t*)&dev;}
uint8_t const *tud_descriptor_configuration_cb(uint8_t i){return i?NULL:config;}
uint16_t const *tud_descriptor_string_cb(uint8_t i,uint16_t lang){
 (void)lang;
 static uint16_t d[32];
 if(i>2)return NULL;
 int n=1;
 if(!i)d[1]=0x409;
 else{
  const char *s=i==1?"Project ATLAS":"WeAct USB Voltmeter";
  for(n=0;s[n];n++)d[n+1]=s[n];
 }
 d[0]=0x0300+2*n+2;
 return d;
}
int main(void){
 board_init();
 RCC_APB2PeriphClockCmd(RCC_APB2Periph_GPIOA|RCC_APB2Periph_ADC1,ENABLE);
 GPIO_InitTypeDef pin={.GPIO_Pin=GPIO_Pin_0,.GPIO_Mode=GPIO_Mode_AIN};
 GPIO_Init(GPIOA,&pin);
 ADC_DeInit(ADC1);
 ADC_CLKConfig(ADC1,ADC_CLK_Div6);
 ADC_InitTypeDef cfg={.ADC_Mode=ADC_Mode_Independent,
  .ADC_ExternalTrigConv=ADC_ExternalTrigConv_None,
  .ADC_DataAlign=ADC_DataAlign_Right,.ADC_NbrOfChannel=1};
 ADC_Init(ADC1,&cfg);
 ADC_RegularChannelConfig(ADC1,ADC_Channel_0,1,ADC_SampleTime_11Cycles);
 ADC_Cmd(ADC1,ENABLE);
 tusb_init();
 uint32_t last=0;
 for(;;){
  tud_task();
  while(tud_cdc_available())tud_cdc_read_char();
  uint32_t now=tusb_time_millis_api();
  if(now-last<100 || !tud_cdc_connected())continue;
  last=now;
  ADC_ClearFlag(ADC1,ADC_FLAG_EOC);
  ADC_SoftwareStartConvCmd(ADC1,ENABLE);
  while(!ADC_GetFlagStatus(ADC1,ADC_FLAG_EOC) && tusb_time_millis_api()-now<5){}
  if(!ADC_GetFlagStatus(ADC1,ADC_FLAG_EOC))continue;
  unsigned v=ADC_GetConversionValue(ADC1);
  if(v>4095 || tud_cdc_write_available()<13)continue;
  char frame[]="ATLAS1,0000\r\n";
  for(int i=10;i>=7;i--){frame[i]='0'+v%10;v/=10;}
  tud_cdc_write(frame,13);
  tud_cdc_write_flush();
 }
}
