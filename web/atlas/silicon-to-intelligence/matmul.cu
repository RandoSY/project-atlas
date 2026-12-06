// One output cell per CUDA thread; FP32, Maxwell-compatible.
#include <cuda_runtime.h>
#include <algorithm>
#include <chrono>
#include <cstdlib>
#include <fstream>
#include <iostream>
#include <vector>
#define CK(x) do { cudaError_t e=(x); if(e!=cudaSuccess){std::cerr<<cudaGetErrorString(e)<<" at "<<__LINE__<<"\n";return 2;} } while(0)
__global__ void matmul(const float* a,const float* b,float* c,int n){
    int col=blockIdx.x*blockDim.x+threadIdx.x;
    int row=blockIdx.y*blockDim.y+threadIdx.y;
    if(row>=n||col>=n)return;
    float sum=0;
    for(int k=0;k<n;k++)sum+=a[row*n+k]*b[k*n+col];
    c[row*n+col]=sum;
}
bool readfile(const char* p,std::vector<float>& v){
    std::ifstream f(p,std::ios::binary);
    return bool(f.read(reinterpret_cast<char*>(v.data()),v.size()*sizeof(float)));
}
double median(std::vector<double> v){
    std::sort(v.begin(),v.end());size_t n=v.size();
    return n%2?v[n/2]:(v[n/2-1]+v[n/2])/2;
}
int main(int argc,char** argv){
    if(argc!=6){std::cerr<<"usage: matmul size repeats a.bin b.bin c.bin\n";return 1;}
    int n=atoi(argv[1]),r=atoi(argv[2]);
    if(n<1||n>2048||r<1||r>30)return 1;
    size_t count=size_t(n)*n,bytes=count*sizeof(float);
    std::vector<float> a(count),b(count),c(count);
    if(!readfile(argv[3],a)||!readfile(argv[4],b))return 1;
    float *da,*db,*dc;
    CK(cudaMalloc(&da,bytes)); CK(cudaMalloc(&db,bytes)); CK(cudaMalloc(&dc,bytes));
    dim3 threads(16,16),blocks((n+15)/16,(n+15)/16);
    CK(cudaMemcpy(da,a.data(),bytes,cudaMemcpyHostToDevice));
    CK(cudaMemcpy(db,b.data(),bytes,cudaMemcpyHostToDevice));
    matmul<<<blocks,threads>>>(da,db,dc,n); CK(cudaGetLastError()); CK(cudaDeviceSynchronize());
    cudaEvent_t start,stop; CK(cudaEventCreate(&start)); CK(cudaEventCreate(&stop));
    std::vector<double> kernel,total;
    for(int i=0;i<r;i++){
        auto t=std::chrono::steady_clock::now();
        CK(cudaMemcpy(da,a.data(),bytes,cudaMemcpyHostToDevice));
        CK(cudaMemcpy(db,b.data(),bytes,cudaMemcpyHostToDevice));
        CK(cudaEventRecord(start));
        matmul<<<blocks,threads>>>(da,db,dc,n); CK(cudaGetLastError());
        CK(cudaEventRecord(stop)); CK(cudaEventSynchronize(stop));
        float ms; CK(cudaEventElapsedTime(&ms,start,stop));
        CK(cudaMemcpy(c.data(),dc,bytes,cudaMemcpyDeviceToHost));
        total.push_back(std::chrono::duration<double,std::milli>(std::chrono::steady_clock::now()-t).count());
        kernel.push_back(ms);
    }
    std::ofstream f(argv[5],std::ios::binary);
    if(!f.write(reinterpret_cast<char*>(c.data()),bytes))return 1;
    std::cout<<"{\"gpu_kernel_median_ms\":"<<median(kernel)<<",\"gpu_transfer_inclusive_median_ms\":"<<median(total)<<"}\n";
    CK(cudaEventDestroy(start)); CK(cudaEventDestroy(stop)); CK(cudaFree(da)); CK(cudaFree(db)); CK(cudaFree(dc));
}
