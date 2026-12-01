#include "rule.hpp"
#include "serial_engine.hpp"
#include <cuda_runtime.h>
#include <algorithm>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <vector>
#define CHECK(x) do {cudaError_t e=(x); if(e!=cudaSuccess){std::fprintf(stderr,"%s: %s\n",#x,cudaGetErrorString(e));std::exit(1);}}while(0)
__global__ void generation(const uint8_t* a,uint8_t* b,size_t n,uint8_t rule) {
    size_t i=size_t(blockIdx.x)*blockDim.x+threadIdx.x;
    if(i<n) b[i]=next_cell(i?a[i-1]:0,a[i],i+1<n?a[i+1]:0,rule);
}
int main(int argc,char**argv) {
    bool bench=argc==2 && std::strcmp(argv[1],"--scale")==0;
    if(argc>2 || (argc==2&&!bench)) {std::fprintf(stderr,"usage: titan [--scale]\n");return 2;}
    const size_t n=bench?1048576:65;
    const int updates=bench?1024:31;
    std::vector<uint8_t> seed(n),out(n),cpu(n),scratch(n);
    seed[n/2]=1; cpu=seed;
    uint8_t *a=nullptr,*b=nullptr;
    CHECK(cudaMalloc(reinterpret_cast<void**>(&a),n)); CHECK(cudaMalloc(reinterpret_cast<void**>(&b),n));
    CHECK(cudaMemcpy(a,seed.data(),n,cudaMemcpyHostToDevice));
    auto print=[&](){CHECK(cudaMemcpy(out.data(),a,n,cudaMemcpyDeviceToHost));
        if(out!=cpu){std::fprintf(stderr,"row mismatch\n");std::exit(1);}
        for(auto c:out) std::putchar(c?'#':'.'); std::putchar('\n');};
    if(!bench) print();
    cudaEvent_t start,stop;CHECK(cudaEventCreate(&start));CHECK(cudaEventCreate(&stop));
    CHECK(cudaEventRecord(start));
    for(int t=0;t<updates;++t){
        generation<<<unsigned((n+255)/256),256>>>(a,b,n,30);CHECK(cudaGetLastError());std::swap(a,b);
        if(!bench){step(cpu.data(),scratch.data(),n,30);cpu.swap(scratch);print();}
    }
    CHECK(cudaEventRecord(stop));CHECK(cudaEventSynchronize(stop));
    if(bench){float ms=0;CHECK(cudaEventElapsedTime(&ms,start,stop));
        CHECK(cudaMemcpy(out.data(),a,n,cudaMemcpyDeviceToHost));
        for(int t=0;t<updates;++t){step(cpu.data(),scratch.data(),n,30);cpu.swap(scratch);}
        if(out!=cpu){std::fprintf(stderr,"scale verification failed\n");return 1;}
        std::printf("%zu cells x %d updates; GPU event time %.3f ms; %.3g cell updates/s; verified\n",n,updates,ms,double(n)*updates/(ms/1000.0));}
    CHECK(cudaEventDestroy(start));CHECK(cudaEventDestroy(stop));CHECK(cudaFree(a));CHECK(cudaFree(b));
}
