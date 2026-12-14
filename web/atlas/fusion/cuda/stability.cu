// ATLAS Fusion CUDA ensemble v0.1. Educational reduced-order model only.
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
struct Result{float demand,q,net,fusion,store,unserved,peakT,error;int mode,trip;};
HD float clip(float x,float a,float b){return fmaxf(a,fminf(b,x));}
HD float rx(float T){
 const float x[]={1,2,5,10,20,50},y[]={.000055f,.0026f,.13f,1.1f,4.2f,8.7f};
 if(T<=1){float t=fmaxf(0,T);return y[0]*t*t*t*t;}
 for(int i=1;i<6;i++)if(T<=x[i])return y[i-1]*expf(logf(y[i]/y[i-1])*logf(T/x[i-1])/logf(x[i]/x[i-1]));
 return y[5];
}
HD Result simulate(int i,int side,float dt){
 int mode=i/(side*side),cell=i%(side*side);
 float demand=25+125.f*(cell%side)/(side-1),q=.7f+.4f*(cell/side)/(side-1);
 float W=0,n=0,E=10000,heat=0,steam=0,peak=0,err=0,netSum=0,fSum=0,unserved=0,window=0;
 int trip=0,steps=(int)(185.f/dt+.5f);
 for(int k=0;k<steps;k++){
  float t=k*dt,load=t<60?25:demand;
  float request=trip?0:(mode?clip((load+165)/.36f+(22500-E)/80,150,700):500);
  float goal=trip?0:clip(sqrtf(request/650),.35f,.9f);
  n+=(goal-n)*dt/8;
  float T=n>1e-4f?W/(3*n*830*.01602176634f):0;
  float F=585.1149067f*n*n*rx(T),alpha=F*(3.5f/17.6f);
  float loss=W/(2.5f*q),want=trip?0:clip(45+(10-T)*18,0,100);
  heat+=(want-heat)*dt/2;
  loss=fminf(loss,W/dt+heat+alpha);
  float old=W+E; W+=dt*(heat+alpha-loss);
  float captured=.93f*(F-alpha+loss);
  float target=clip((load+55+heat/.5f)/.36f,0,800);
  steam+=(target-steam)*dt/12;
  float avail=E/dt+captured,used=fminf(steam,avail);
  float dump=fminf(fmaxf(0,(E-32500)/15),fminf(500.f,fmaxf(0,avail-used)));
  E=fmaxf(0,E+dt*(captured-used-dump));
  float net=.36f*used-55-heat/.5f;
  err=fmaxf(err,fabsf(W+E-old-dt*(heat+F-used-dump-.07f*(F-alpha+loss))));
  peak=fmaxf(peak,T);
  if(E>46000||T>23)trip=1;
  if(t>=155){netSum+=net*dt;fSum+=F*dt;unserved+=fmaxf(0,load-net)*dt;window+=dt;}
 }
 return {demand,q,netSum/window,fSum/window,E/3600,unserved/3600,peak,err,mode,trip};
}
#ifdef __CUDACC__
__global__ void ensemble(Result* out,int side,float dt){
 int i=blockIdx.x*blockDim.x+threadIdx.x;
 if(i<2*side*side)out[i]=simulate(i,side,dt);
}
#define CK(x) do{cudaError_t e=(x);if(e!=cudaSuccess){fprintf(stderr,"%s: %s\n",#x,cudaGetErrorString(e));return 2;}}while(0)
#endif
int main(int argc,char**argv){
 int side=128;float dt=.1f;bool cpu=false;
 for(int i=1;i<argc;i++){
  if(!strcmp(argv[i],"--cpu"))cpu=true;
  else if(!strcmp(argv[i],"--side")&&i+1<argc)side=atoi(argv[++i]);
  else if(!strcmp(argv[i],"--dt")&&i+1<argc)dt=atof(argv[++i]);
  else{fprintf(stderr,"Use --side 2..512 --dt 0.05 or 0.1 --cpu\n");return 1;}
 }
 if(side<2||side>512||(dt!=.1f&&dt!=.05f))return 1;
#ifndef __CUDACC__
 cpu=true;
#endif
 int N=2*side*side;std::vector<Result> r(N);
 auto begin=std::chrono::steady_clock::now();
#ifdef __CUDACC__
 if(!cpu){
  cudaDeviceProp p;CK(cudaGetDeviceProperties(&p,0));
  fprintf(stderr,"GPU %s; capability %d.%d\n",p.name,p.major,p.minor);
  Result*d=nullptr;CK(cudaMalloc((void**)&d,N*sizeof(Result)));
  cudaEvent_t a,b;CK(cudaEventCreate(&a));CK(cudaEventCreate(&b));CK(cudaEventRecord(a));
  ensemble<<<(N+127)/128,128>>>(d,side,dt);CK(cudaGetLastError());CK(cudaEventRecord(b));CK(cudaEventSynchronize(b));
  float ms;CK(cudaEventElapsedTime(&ms,a,b));fprintf(stderr,"Kernel %.3f ms\n",ms);
  CK(cudaMemcpy(r.data(),d,N*sizeof(Result),cudaMemcpyDeviceToHost));CK(cudaFree(d));CK(cudaEventDestroy(a));CK(cudaEventDestroy(b));
 }else
#endif
 {for(int i=0;i<N;i++)r[i]=simulate(i,side,dt);}
 fprintf(stderr,"%s: %d trajectories, %.3f seconds including setup and transfers\n",cpu?"CPU":"CUDA",N,std::chrono::duration<double>(std::chrono::steady_clock::now()-begin).count());
 for(int j=0;j<17;j++){int i=(long long)j*(N-1)/16;auto a=r[i],b=simulate(i,side,dt);
 if(!std::isfinite(a.net)||!std::isfinite(a.store)||a.store<0||a.error>.15f||fabsf(a.net-b.net)>.25f||fabsf(a.fusion-b.fusion)>.5f||fabsf(a.store-b.store)>.01f||a.trip!=b.trip){fprintf(stderr,"Reference check failed at %d\n",i);return 3;}}
 fprintf(stderr,"17 host reference checks passed\n");
 printf("mode,demand_mw,confinement_factor,mean_net_mw,mean_fusion_mw,final_store_mwh,unserved_mwh,peak_kev,max_step_error_mj,tripped\n");
 for(auto a:r)printf("%s,%.6g,%.6g,%.7g,%.7g,%.7g,%.7g,%.7g,%.7g,%d\n",a.mode?"auto":"manual",a.demand,a.q,a.net,a.fusion,a.store,a.unserved,a.peakT,a.error,a.trip);
}
