// ATLAS: D-T plasma energy balance and required confinement time.
// Independent implementation of Bosch & Hale, Nuclear Fusion 32 (1992) 611,
// Table VII; checked against LLNL pyPICfusion/_BoschHale_library.py sigmav.
// https://github.com/llnl/pyPICfusion/blob/master/_BoschHale_library.py
// Educational instantaneous model, not a physical reactor validation.
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <vector>
#ifdef __CUDACC__
#include <cuda_runtime.h>
#define HD __host__ __device__
static void check(cudaError_t e){if(e!=cudaSuccess){fprintf(stderr,"%s\n",cudaGetErrorString(e));exit(2);}}
#else
#define HD
#endif
struct Result {double T, n20, reactivity, stored, alpha, required, no_external;};
HD double dt_reactivity(double T) {
    const double theta=T/(1-T*(0.0151361+T*(0.00460643-T*0.000106750))/(1+T*(0.0751886+T*(0.0135+T*0.00001366))));
    const double xi=pow(34.3827*34.3827/(4*theta),1.0/3.0);
    return 1e-6*1.17302e-9*theta*sqrt(xi/(1124656*T*T*T))*exp(-3*xi); // m^3/s
}
HD Result evaluate(double T,double n20) {
    const double n=n20*1e20, V=830, H=50;
    const double W=3*n*V*T*1.602176634e-16/1e6; // MJ; equal ion/electron temperatures
    const double sv=dt_reactivity(T);
    const double A=n*n/4*sv*V*3.5*1.602176634e-13/1e6; // MW; full alpha deposition
    return {T,n20,sv,W,A,W/(H+A),W/A};
}
HD Result sample(int id,int side){return evaluate(10+10.0*(id/side)/(side-1),0.5+0.5*(id%side)/(side-1));}
#ifdef __CUDACC__
__global__ void sweep(Result *out,int side,int count){int id=blockIdx.x*blockDim.x+threadIdx.x;if(id<count)out[id]=sample(id,side);}
#endif
int main(int argc,char **argv){
    int side=11;bool cpu=false;
    for(int i=1;i<argc;i++){
        if(!strcmp(argv[i],"--cpu"))cpu=true;
        else if(!strcmp(argv[i],"--side") && i+1<argc)side=atoi(argv[++i]);
        else {fprintf(stderr,"usage: atlas_dt_balance [--cpu] [--side 2..1000]\n");return 1;}
    }
    if(side<2||side>1000)return 1;
#ifndef __CUDACC__
    cpu=true;
#endif
    const int count=side*side;std::vector<Result> out(count);
    if(cpu){for(int i=0;i<count;i++)out[i]=sample(i,side);}
#ifdef __CUDACC__
    else {Result *d=nullptr;check(cudaMalloc((void**)&d,count*sizeof(Result)));sweep<<<(count+255)/256,256>>>(d,side,count);check(cudaGetLastError());check(cudaDeviceSynchronize());check(cudaMemcpy(out.data(),d,count*sizeof(Result),cudaMemcpyDeviceToHost));check(cudaFree(d));}
#endif
    // Check every result against the host implementation and physical units.
    for(int i=0;i<count;i++){
        const auto p=out[i], q=sample(i,side);
        if(!std::isfinite(p.required)||p.required<=0||fabs(p.required-q.required)>1e-9||fabs(p.no_external-q.no_external)>1e-9||fabs(p.stored/p.required-50-p.alpha)>1e-8)return 3;
    }
    fprintf(stderr,"%s: %d cases checked\n",cpu?"CPU":"CUDA",count);
    puts("T_keV,n_1e20_m3,reactivity_m3_s,stored_MJ,alpha_MW,required_tau_s,no_external_tau_s");
    for(auto p:out)printf("%.17g,%.17g,%.17g,%.17g,%.17g,%.17g,%.17g\n",p.T,p.n20,p.reactivity,p.stored,p.alpha,p.required,p.no_external);
}
