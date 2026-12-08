/* Browser event-to-GPIO bridge. PIC firmware measures the reaction. */
(function(root){
'use strict';
class ReactionDriver{
 constructor(cpu,now,stateAddress=19){this.cpu=cpu;this.stateAddress=stateAddress;this.wall=now;this.pending=false;this.from=-1;this.carry=0;this.interrupted=false;}
 get state(){return this.cpu.r[this.stateAddress];}
 step(){const c=this.cpu;c.clockHz=0;c.input=this.pending?2:0;c.step();
  if(this.pending&&this.state!==this.from){this.pending=false;c.input=0;c.sample();}
 }
 advance(now){
  const delta=Math.max(0,now-this.wall);
  if(delta>200){this.interrupted=true;this.pending=false;this.cpu.input=0;return false;}
  this.wall=now;const budget=delta*1000+this.carry;this.carry=budget-Math.floor(budget);
  const limit=this.cpu.cycles+Math.floor(budget);
  while(this.cpu.cycles<limit){
   const prev=this.state;this.step();
   if(prev!==2&&this.state===2){this.carry=0;return true;}
  }
  return true;
 }
 press(now){
  if(this.interrupted||this.pending||this.state===6)return false;
  const visible=this.state;
  if(visible===2&&!this.advance(now))return false;
  if(visible===2&&this.state!==2)return false;
  this.wall=now;this.carry=0;this.from=this.state;this.pending=true;
  const limit=this.cpu.cycles+12000;
  while(this.pending&&this.cpu.cycles<limit)this.step();
  return true;
 }
 stop(){this.pending=false;this.cpu.input=0;this.interrupted=true;}
}
root.ReactionDriver=ReactionDriver;
if(typeof module!=='undefined')module.exports={ReactionDriver};
})(typeof globalThis!=='undefined'?globalThis:this);
