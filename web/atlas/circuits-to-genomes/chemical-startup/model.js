function concentration(t,b,c,x0,K=1){
  const q=b+c*x0,A=b+c*K,y0=K-x0;
  if(q===0||y0===0)return x0;
  const e=Math.exp(-A*t);
  return K-A*y0*e/(q+c*y0*e);
}

function sample(b,c,x0){
  return Array.from({length:201},(_,i)=>{const t=i/5;return {t,ordinary:concentration(t,b,0,x0),feedback:concentration(t,b,c,x0)};});
}

function halfTime(b,c,x0,K=1){
  if(x0>=K/2)return 0;
  const q=b+c*x0,A=b+c*K;
  if(q===0)return null;
  return Math.log((b+c*K/2)*(K-x0)/(q*(K/2)))/A;
}
export { concentration, sample, halfTime };
