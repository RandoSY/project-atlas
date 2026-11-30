/* Run: node tests/core.test.js */
"use strict";
const A=require("../src/core.js"), assert=require("node:assert/strict");
let count=0;const test=(name,fn)=>{fn();count++;console.log("PASS "+name)},close=(a,b,t=1e-9)=>assert.ok(Math.abs(a-b)<t,a+" != "+b);
test("four valid fixtures",()=>{for(const n of ["MathBot","SQM+","SDL","IAS"])assert.equal(A.validate(A.fixture(n)).provenance,"synthetic")});
test("invalid time and channel",()=>{let s=A.fixture("MathBot");s.samples[1].t_ms=0;assert.throws(()=>A.validate(s));s=A.fixture("MathBot");s.samples[0].values.fake=1;assert.throws(()=>A.validate(s))});
test("statistics and missing",()=>{let s=A.stats([1,2,3,null]);close(s.mean,2);close(s.sd,1);close(s.median,2);assert.equal(A.stats([]).mean,null)});
test("derivative and integral",()=>{let p=[[0,0],[1,10],[2,20]];assert.deepEqual(A.derivative(p),[[.5,10],[1.5,10]]);close(A.integrate(p).area,20);close(A.integrate(p,1,"left").area,10)});
test("gap coverage",()=>{let p=[[0,1],[1,null],[2,1],[3,1]];let r=A.integrate(p);close(r.area,1);close(r.covered_s,1);assert.equal(r.gaps,2);assert.equal(A.derivative(p)[0][1],null)});
test("regression",()=>{let r=A.regression([[1,3],[2,5],[3,7]]);close(r.slope,2);close(r.intercept,1);close(r.r2,1)});
test("FFT known 1.5625 Hz",()=>{let r=A.spectrum(A.points(A.fixture("SQM+"),"accel"));close(r.peak_hz,1.5625);assert.equal(r.n,256)});
test("FFT rejects nonuniform and missing",()=>{let p=A.points(A.fixture("SQM+"),"accel");p[2][0]+=.01;assert.throws(()=>A.spectrum(p));p=A.points(A.fixture("SQM+"),"accel");p[2][1]=null;assert.throws(()=>A.spectrum(p))});
test("calibration bias and RMSE",()=>{let r=A.calibration([[10,11],[20,19]]);close(r.bias,0);close(r.mae,1);close(r.rmse,1)});
test("MathBot import provenance",()=>{let r=A.fromMathBot({kind:"motion",lab:"03",provenance:"synthetic",rows:[[0,80,0],[1000,70,10]]});assert.equal(r.provenance,"synthetic");close(r.samples[1].values.position,10);r=A.fromMathBot({kind:"motion",provenance:"live robot",rows:[[0,80,0]]});assert.equal(r.provenance,"imported")});
test("CSV missing and safe text",()=>{let s=A.fixture("SDL");s.id="=formula";s.samples[0].values.temp=null;let c=A.csv(s);assert.ok(c.includes("'=formula"));assert.ok(c.includes('"missing"'))});
test("invalid stride",()=>assert.throws(()=>A.derivative([[0,1],[1,2]],0)));
console.log(count+" tests passed");
