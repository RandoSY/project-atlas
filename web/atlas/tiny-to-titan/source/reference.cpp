#include "serial_engine.hpp"
#include <iostream>
#include <algorithm>
#include <cassert>
int main() {
    const uint8_t truth[]={0,1,1,1,1,0,0,0};
    for(unsigned i=0;i<8;++i) assert(next_cell((i>>2)&1,(i>>1)&1,i&1,30)==truth[i]);
    uint8_t a[65]={},b[65]={}; a[32]=1;
    uint8_t *current=a,*next=b;
    for(int t=0;t<32;++t) {
        for(int i=0;i<65;++i) std::cout<<(current[i]?'#':'.');
        std::cout<<'\n';
        if(t<31) {step(current,next,65,30);std::swap(current,next);}
    }
}
