const assert=require('node:assert/strict');
const flight=require('./model.js');
for(const T of [16000,20000,24000])for(const A of [.15,.25,.35])for(let s=1;s<=6;s++){
 let last=Infinity;
 for(const d of [1,.1,.01,.001]){
  const {rows,peak}=flight(s,d,T,A),end=rows.at(-1);
  assert.equal(end.t,80);assert.equal(end.m,s===1?1000:200);
  assert(rows.every(r=>r.v>=0 && r.a>=0 && Number.isFinite(r.h) && r.q<=rows[peak].q));
  if(s<3){
   const err=s===1?Math.abs(end.h-T/1000*3200):Math.abs(end.v-T/10*Math.log(5));
   assert(err<last);last=err;
  }
 }
}
const run=flight(5,.01);
assert.equal(run.rows[run.peak].t,42.65);
assert(Math.abs(flight(6,.01).rows.at(-1).h-47604.15)<.01);
console.log('216 model runs passed');
