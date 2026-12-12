// ATLAS BioMathematics v0.1. CUDA 12.x / sm_52. One thread per replicate.
#include <cuda_runtime.h>
#include <curand_kernel.h>
#include <cmath>
#include <iostream>
#include <iomanip>
#include <string>
#include <stdexcept>
#include <vector>
#include <cstdlib>
#include <climits>
#define CHECK(x) do { cudaError_t e=(x); if(e!=cudaSuccess) throw std::runtime_error(cudaGetErrorString(e)); } while(0)
using ULL=unsigned long long;
using RNG=curandStatePhilox4_32_10_t;
__device__ int binomial(int n,double p,RNG* rng) {
    if(p<=0) return 0; if(p>=1) return n;
    bool flip=p>0.5; if(flip) p=1-p;
    double logq=log1p(-p); int remain=n, count=0;
    while(remain>0) {
        double gap=floor(log(curand_uniform_double(rng))/logq);
        if(gap>=remain) break;
        remain-=static_cast<int>(gap)+1; ++count;
    }
    return flip?n-count:count;
}
__global__ void wf(int n,double s,double h,int trials,int generations,ULL seed,ULL* counts) {
    int id=blockIdx.x*blockDim.x+threadIdx.x; if(id>=trials)return;
    RNG rng; curand_init(seed,id,0,&rng); int m=2*n,k=1;
    for(int gen=0;gen<generations && k>0 && k<m;++gen) {
        double p=double(k)/m,q=1-p;
        double f=(p*p*(1+2*s)+p*q*(1+2*h*s))/(q*q+2*p*q*(1+2*h*s)+p*p*(1+2*s));
        k=binomial(m,f,&rng);
    }
    atomicAdd(&counts[k==m?0:k==0?1:2],1ULL);
}
__global__ void nucleotide(int trials,ULL seed,ULL code,int len,ULL* count) {
    int id=blockIdx.x*blockDim.x+threadIdx.x; if(id>=trials)return;
    RNG rng; curand_init(seed,id,0,&rng);
    ULL c=code; bool ok=true;
    for(int j=0;j<len;++j) { if((curand(&rng)&3U)!=(c&3ULL)){ok=false;break;} c>>=2; }
    if(ok) atomicAdd(count,1ULL);
}
double fixation(int n,double s) {
    if(s==0)return 1./(2*n);
    if(s>0)return std::expm1(-2*s)/std::expm1(-4*n*s);
    double a=-2*s,b=-4*n*s; return std::exp(a-b)*(-std::expm1(-a))/(-std::expm1(-b));
}
std::vector<ULL> run_wf(int n,double s,double h,int t,int g,ULL seed) {
    ULL* dev=nullptr; CHECK(cudaMalloc((void**)&dev,3*sizeof(ULL))); CHECK(cudaMemset(dev,0,3*sizeof(ULL)));
    wf<<<(t+127)/128,128>>>(n,s,h,t,g,seed,dev); CHECK(cudaGetLastError());
    std::vector<ULL> out(3); CHECK(cudaMemcpy(out.data(),dev,3*sizeof(ULL),cudaMemcpyDeviceToHost)); CHECK(cudaFree(dev)); return out;
}
void row(int n,double s,double h,int t,int g,ULL seed) {
    auto c=run_wf(n,s,h,t,g,seed);
    std::cout<<n<<','<<s<<','<<h<<','<<t<<','<<g<<','<<seed<<','<<c[0]<<','<<c[1]<<','<<c[2]<<','<<double(c[0])/t<<','<<double(c[0]+c[2])/t<<',';
    if(h==.5)std::cout<<fixation(n,s); std::cout<<'\n';
}
const char* header="N,s,h,trials,max_generations,seed,fixed,lost,unresolved,fixation_lower,fixation_upper,diffusion_approx";
int main(int argc,char** argv) try {
    std::cout<<std::setprecision(12);
    if(argc<2) throw std::runtime_error("usage: biomath nucleotide TARGET TRIALS SEED | drift N TRIALS GENERATIONS SEED | selection N TRIALS GENERATIONS SEED S H | gulo N TRIALS GENERATIONS SEED BENEFIT PENALTY H");
    std::string mode=argv[1];
    if(mode=="nucleotide") {
        if(argc!=5)throw std::runtime_error("nucleotide TARGET TRIALS SEED");
        std::string target=argv[2], bases="ACGT"; int t=std::stoi(argv[3]); ULL seed=std::stoull(argv[4]); ULL code=0;
        if(target.empty()||target.size()>30||t<1||t>10000000)throw std::runtime_error("invalid target length or trials");
        for(auto it=target.rbegin();it!=target.rend();++it){auto j=bases.find(*it);if(j==std::string::npos)throw std::runtime_error("target must be uppercase ACGT");code=(code<<2)|j;}
        ULL *d=nullptr,count=0; CHECK(cudaMalloc((void**)&d,sizeof(ULL)));CHECK(cudaMemset(d,0,sizeof(ULL)));
        nucleotide<<<(t+127)/128,128>>>(t,seed,code,int(target.size()),d);CHECK(cudaGetLastError());CHECK(cudaMemcpy(&count,d,sizeof(ULL),cudaMemcpyDeviceToHost));CHECK(cudaFree(d));
        std::cout<<"model,target,trials,matches,observed,expected,seed\niid_uniform,"<<target<<','<<t<<','<<count<<','<<double(count)/t<<','<<std::pow(4.,-double(target.size()))<<','<<seed<<'\n';return 0;
    }
    if((mode=="drift"&&argc!=6)||(mode=="selection"&&argc!=8)||(mode=="gulo"&&argc!=9)||(mode!="drift"&&mode!="selection"&&mode!="gulo"))throw std::runtime_error("invalid mode or argument count");
    int n=std::stoi(argv[2]),t=std::stoi(argv[3]),g=std::stoi(argv[4]); ULL seed=std::stoull(argv[5]);
    if(n<1||n>10000||t<1||t>10000000||g<1)throw std::runtime_error("invalid N, trials or generations");
    if(mode=="gulo") {
        double b=std::stod(argv[6]),c=std::stod(argv[7]),h=std::stod(argv[8]);
        if(!(b>=0&&b<=.2&&c>=0&&c<=.2&&h>=0&&h<=1))throw std::runtime_error("invalid toy parameters");
        std::cout<<"diet,benefit,penalty,"<<header<<'\n';
        for(int i=0;i<5;i++){double d=i*.25;std::cout<<d<<','<<b<<','<<c<<',';row(n,(b-c*(1-d))/2,h,t,g,seed+i);}
    } else {
        double s=mode=="drift"?0:std::stod(argv[6]),h=mode=="drift"?.5:std::stod(argv[7]);
        if(!(s>=-.1&&s<=.1&&h>=0&&h<=1))throw std::runtime_error("invalid s or dominance");
        std::cout<<header<<'\n';row(n,s,h,t,g,seed);
    } return 0;
} catch(const std::exception& e){std::cerr<<e.what()<<'\n';return 1;}
