// ATLAS Fusion CIR: educational instantaneous plasma balance, CPU/CUDA.
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <vector>
#include <chrono>
#ifdef __CUDACC__
#include <cuda_runtime.h>
#define HD __host__ __device__
#else
#define HD
#endif
struct Case {double T,n,tau,W,F,A,L,net;};
HD Case compute(int id,int m){
 int i=id/(m*m),j=id/m%m,k=id%m;
 double T=10+10.0*i/(m-1),n=.5+.5*j/(m-1),tau=1+3.0*k/(m-1);
 double W=3*n*1e20*830*T*1.602176634e-16/1e6;
 double F=n*n*1e40/4*1.1e-22*pow(T/10,log(4.2/1.1)/log(2.0))*830*17.6*1.602176634e-13/1e6;
 double A=F*3.5/17.6,L=W/tau;return {T,n,tau,W,F,A,L,50+A-L};
}
#ifdef __CUDACC__
__global__ void kernel(Case *out,int m,int N){int id=blockDim.x*blockIdx.x+threadIdx.x;if(id<N)out[id]=compute(id,m);}
void check(cudaError_t e){if(e!=cudaSuccess){fprintf(stderr,"CUDA: %s\n",cudaGetErrorString(e));exit(2);}}
#endif
int main(int argc,char**argv){bool cpu=false;int m=100;for(int i=1;i<argc;i++){if(!strcmp(argv[i],"--cpu"))cpu=true;else if(!strcmp(argv[i],"--side")&&i+1<argc)m=atoi(argv[++i]);else return 1;}if(m<2||m>100)return 1;
#ifndef __CUDACC__
cpu=true;
#endif
 int N=m*m*m;std::vector<Case> v(N);auto start=std::chrono::steady_clock::now();
 if(cpu){for(int i=0;i<N;i++)v[i]=compute(i,m);}
#ifdef __CUDACC__
 else{Case *d=nullptr;check(cudaMalloc((void**)&d,N*sizeof(Case)));kernel<<<(N+255)/256,256>>>(d,m,N);check(cudaGetLastError());check(cudaDeviceSynchronize());check(cudaMemcpy(v.data(),d,N*sizeof(Case),cudaMemcpyDeviceToHost));check(cudaFree(d));}
#endif
 double ms=std::chrono::duration<double,std::milli>(std::chrono::steady_clock::now()-start).count(),err=0;
 for(int i=0;i<N;i++){Case p=v[i];if(!std::isfinite(p.net)||fabs(p.net-(50+p.A-p.L))>1e-8)return 3;}
 for(int j=0;j<17;j++){int i=(N-1)*j/16;err=fmax(err,fabs(v[i].net-compute(i,m).net));}if(err>1e-8)return 4;
 fprintf(stderr,"%s: %d cases, %.3f ms including transfers, 17 CPU spot-check max error %.3g MW\n",cpu?"CPU":"CUDA",N,ms,err);
 puts("T_keV,n_1e20_m3,tau_s,W_MJ,fusion_MW,alpha_MW,loss_MW,net_heating_MW");for(auto p:v)printf("%.17g,%.17g,%.17g,%.17g,%.17g,%.17g,%.17g,%.17g\n",p.T,p.n,p.tau,p.W,p.F,p.A,p.L,p.net);
}
