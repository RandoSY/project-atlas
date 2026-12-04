'use strict';
function order(op,a=0){return ((a<<5)|(op<<1)|1)>>>0}
function number(n){return (Math.round(n*2**30)*2)>>>0}
function value(w){return (w|0)/2**31}
const opnames=["HALT","LOAD","ADD","SUB","STORE","JUMP","JZ","INPUT","OUTPUT"];
class Machine{
 constructor(){this.load([])}
 load(words){this.m=Array.from({length:32},(_,i)=>(words[i]??0)>>>0);this.reset()}
 reset(){this.t=0;this.pc=0;this.ca=0;this.ir=0;this.kind="FETCH";this.target=0;this.word=0;this.carry=0;this.sum=0;this.active=false;this.halted=false;this.input=number(.25);this.output=[];this.note="Await first order";this.trace=[];this.count=0}
 tick(){if(this.halted)return;const slot=Math.floor(this.t/32)%32,bit=this.t%32;
 if(!this.active&&bit===0&&slot===this.target){this.active=true;this.word=0;this.sum=0;this.carry=this.kind==="SUB"?1:0}
 if(this.active){const source=this.kind==="STORE"?this.ca:this.kind==="INPUT"?this.input:this.m[slot];const b=(source>>>bit)&1;
 if(this.kind==="STORE"||this.kind==="INPUT"){this.m[slot]=((this.m[slot]&~(1<<bit))|(b<<bit))>>>0}
 this.word=(this.word|(b<<bit))>>>0;
 if((this.kind==="ADD"||this.kind==="SUB")&&bit>0){const q=((this.ca>>>bit)&1)+(this.kind==="SUB"?1-b:b)+this.carry;this.sum=(this.sum|((q&1)<<bit))>>>0;this.carry=q>>>1}
 }
 this.t++;
 if(this.active&&bit===31){this.active=false;const k=this.kind,w=this.word;
 this.note=k+" @ "+slot.toString(16).toUpperCase()+" = "+w.toString(16).padStart(8,"0").toUpperCase();
 if(k==="FETCH"){this.ir=w;this.pc=(this.pc+1)&31;this.count++;if(!(w&1)){this.ca=w;this.target=this.pc;this.note+=" · immediate number → CA"}
 else {const op=(w>>>1)&15,a=(w>>>5)&31;
 if(op===0){this.halted=true;this.note+=" · HALT"}else if(op===5||op===6){if(op===5||this.ca===0)this.pc=a;this.target=this.pc;this.note+=" · next order "+this.pc}
 else if(op>=1&&op<=8){this.kind=opnames[op];this.target=a;this.note+=" · "+this.kind+" "+a}
 else{this.halted=true;this.note+=" · invalid teaching order"}}}
 else{if(k==="LOAD"||k==="ADD"||k==="SUB"||k==="OUTPUT"){if(w&1){this.halted=true;this.note+=" · number expected"}else if(k==="LOAD")this.ca=w;else if(k==="ADD"||k==="SUB")this.ca=this.sum;else this.output.push(value(w))}
 this.kind="FETCH";this.target=this.pc}
 this.trace.push([this.t,slot,k,this.note]);if(this.trace.length>2000)this.trace.shift();
 }}
}
const examples={"sum":[515,549,585,593,1,0,0,0,0,0,0,0,0,0,0,0,402653184,536870912],"input":[527,515,549,585,593,1,0,0,0,0,0,0,0,0,0,0,402653184,536870912],"loop":[515,551,521,529,205,11,1,0,0,0,0,0,0,0,0,0,402653184,134217728]};
