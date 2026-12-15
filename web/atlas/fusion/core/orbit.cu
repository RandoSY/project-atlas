// ATLAS Fusion core v0.1: normalized test particles, uniform B along +z.
// No self-consistent fields, collisions, tokamak confinement, or reactor prediction.
// CPU: g++ -O3 -x c++ orbit.cu -o orbit
// GPU: nvcc -O3 -std=c++14 -arch=sm_52 orbit.cu -o orbit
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
constexpr double PI=3.14159265358979323846;
constexpr double DT=.04;
constexpr int STEPS=1000;
struct Result { double x,y,z,vx,vy,vz,error; };
HD Result simulate(int i){
 double B=.5+1.5*(i%256)/255.0;
 double a=(5+85*(i/256%256)/255.0)*PI/180;
 double phase=2*PI*((i*17)%257)/257.0;
 Result p={0,0,0,sin(a)*cos(phase),sin(a)*sin(phase),cos(a),0};
 double t=B*DT/2,s=2*t/(1+t*t);
 for(int j=0;j<STEPS;j++){
  double ux=p.vx+p.vy*t,uy=p.vy-p.vx*t;
  p.vx+=uy*s;p.vy-=ux*s;p.x+=DT*p.vx;p.y+=DT*p.vy;p.z+=DT*p.vz;
  double e=fabs(p.vx*p.vx+p.vy*p.vy+p.vz*p.vz-1);if(e>p.error)p.error=e;
 } return p;
}
#ifdef __CUDACC__
__global__ void kernel(Result* out,int n){int i=blockIdx.x*blockDim.x+threadIdx.x;if(i<n)out[i]=simulate(i);}
void check(cudaError_t e){if(e!=cudaSuccess){fprintf(stderr,"CUDA: %s\n",cudaGetErrorString(e));exit(2);}}
#endif
int main(int argc,char**argv){
 bool cpu=false;int n=65536;
 for(int k=1;k<argc;k++){if(!strcmp(argv[k],"--cpu"))cpu=true;else if(!strcmp(argv[k],"--n")&&k+1<argc)n=atoi(argv[++k]);else{fprintf(stderr,"Usage: orbit [--cpu] [--n 1..65536]\n");return 1;}}
 if(n<1||n>65536)return 1;
 #ifndef __CUDACC__
 cpu=true;
 #endif
 std::vector<Result> out(n);auto start=std::chrono::steady_clock::now();
 if(cpu){for(int i=0;i<n;i++)out[i]=simulate(i);}
 #ifdef __CUDACC__
 else{Result* dev=nullptr;check(cudaMalloc((void**)&dev,n*sizeof(Result)));kernel<<<(n+255)/256,256>>>(dev,n);check(cudaGetLastError());check(cudaDeviceSynchronize());check(cudaMemcpy(out.data(),dev,n*sizeof(Result),cudaMemcpyDeviceToHost));check(cudaFree(dev));}
 #endif
 double ms=std::chrono::duration<double,std::milli>(std::chrono::steady_clock::now()-start).count(),err=0,agreement=0;
 for(int i=0;i<n;i++){if(!std::isfinite(out[i].error)||!std::isfinite(out[i].x)||!std::isfinite(out[i].y)||!std::isfinite(out[i].z)||out[i].error>1e-9)return 3;if(out[i].error>err)err=out[i].error;}
 for(int j=0;j<17;j++){int i=(n-1)*j/16;Result q=simulate(i),p=out[i];double d=fmax(fabs(p.x-q.x),fmax(fabs(p.y-q.y),fabs(p.z-q.z)));if(d>agreement)agreement=d;}
 fprintf(stderr,"%s: %d particles x %d steps, %.3f ms wall time, max speed squared error %.3g, 17 CPU position spot checks max difference %.3g\n",cpu?"CPU":"CUDA",n,STEPS,ms,err,agreement);
 if(agreement>1e-8)return 4;
 puts("id,B,pitch_deg,phase_rad,x,y,z,vx,vy,vz,max_speed2_error");
 for(int i=0;i<n;i++){Result p=out[i];printf("%d,%.17g,%.17g,%.17g,%.17g,%.17g,%.17g,%.17g,%.17g,%.17g,%.17g\n",i,.5+1.5*(i%256)/255.0,5+85*(i/256%256)/255.0,2*PI*((i*17)%257)/257.0,p.x,p.y,p.z,p.vx,p.vy,p.vz,p.error);}
}
