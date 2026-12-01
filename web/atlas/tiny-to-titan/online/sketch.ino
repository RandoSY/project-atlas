#include <TinyDebug.h>
#include <stdint.h>
#ifdef __CUDACC__
#define BOTH __host__ __device__
#else
#define BOTH
#endif
// Inputs must be 0 or 1. All architectures use this exact function.
BOTH inline uint8_t next_cell(uint8_t l, uint8_t c, uint8_t r, uint8_t rule) {
    return (rule >> ((l << 2) | (c << 1) | r)) & 1u;
}

static uint8_t a[65]={}, b[65]={};
void setup() {
  Debug.begin();
  a[32]=1;
  uint8_t *current=a, *next=b;
  for(uint8_t t=0;t<32;t++) {
    for(uint8_t i=0;i<65;i++) Debug.print(current[i]?'#':'.');
    Debug.println();
    if(t==31) break;
    for(uint8_t i=0;i<65;i++)
      next[i]=next_cell(i?current[i-1]:0,current[i],i<64?current[i+1]:0,30);
    uint8_t* tmp=current; current=next; next=tmp;
  }
}
void loop() {}
