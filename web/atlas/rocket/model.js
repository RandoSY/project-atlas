// Forward Euler. Each row describes the state before the next update.
// The final row is the left-hand limit at engine cutoff.
function flight(stage,dt,T=20000,area=0.25){
  const rows=[];
  let h=0,v=0,peak=0;
  const n=Math.round(80/dt);
  for(let i=0;i<=n;i++){
    const t=i*dt, m=stage===1?1000:1000-10*t;
    const g=stage<3?0:9.81*(stage===6?(6371000/(6371000+h))**2:1);
    const rho=stage<4?0:1.225*(stage===4?1:Math.exp(-h/8500));
    const q=rho*v*v/2, D=q*0.5*area, a=(T-D)/m-g;
    rows.push({t,m,a,v,h,D,q,rho,g});
    if(q>rows[peak].q) peak=i;
    if(i<n){
      h+=v*dt;
      v+=a*dt;
    }
  }
  return {rows,peak};
}
if(typeof module!=='undefined')module.exports=flight;
