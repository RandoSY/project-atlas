/* Inverted 9600 baud 8N1 from selected emulated GPIO. */
(function(root){
'use strict';
const BIT=1000000/9600;
class AtlasSerialReceiver{
 constructor(pin=0){if(![0,1,2].includes(pin))throw Error('UART TX must be GP0–GP2');this.pin=pin;this.reset();}
 reset(){this.cursor=-1;this.pending='';this.raw='';this.messages=[];}
 scan(trace,cycles){
  const at=(t,start)=>{let v=(trace[start][1]>>this.pin)&1;for(let j=start+1;j<trace.length&&trace[j][0]<=t;j++)v=(trace[j][1]>>this.pin)&1;return v;};
  for(let i=1;i<trace.length;i++){
   const t=trace[i][0];if(t<=this.cursor||!(((trace[i][1]>>this.pin)&1))||(((trace[i-1][1]>>this.pin)&1)))continue;
   if(cycles<t+BIT*10)break;
   if(at(t+BIT*.5,i)!==1||at(t+BIT*9.5,i)!==0){this.cursor=t;continue;}
   let byte=0;for(let b=0;b<8;b++)byte|=(1-at(t+BIT*(1.5+b),i))<<b;
   this.cursor=t+BIT*9.5;this.accept(byte);
  }
 }
 accept(byte){
  const ch=String.fromCharCode(byte);this.raw=(this.raw+ch).slice(-16000);
  if(ch==='R'){this.pending='R';return;}
  if(!this.pending)return;
  this.pending+=ch;
  if(ch==='\n'){
   const m=this.pending.match(/^R,([345]),(\d{4})\r\n$/);
   if(m){const state=Number(m[1]);this.messages.push({state,outcome:({3:'HIT',4:'FALSE_START',5:'TIMEOUT'})[state],ms:state===4?null:Number(m[2]),raw:this.pending});}
   this.pending='';
  }else if(this.pending.length>12)this.pending='';
 }
}
root.AtlasSerialReceiver=AtlasSerialReceiver;
if(typeof module!=='undefined')module.exports={AtlasSerialReceiver};
})(typeof globalThis!=='undefined'?globalThis:this);
