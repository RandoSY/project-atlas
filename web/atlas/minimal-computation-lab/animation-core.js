/* Live educational views. All measurements are taken from the current PIC CPU. */
(function(root){'use strict';
const descriptions={
'01':['One-bit output','Observe GP0 after TRIS and BSF.'],
'02':['Byte arithmetic','Watch W, RAM 10 and the carry/zero flags.'],
'03':['Switch-controlled output','Change GP1; observe the actual GP0 response.'],
'04':['Software delay','Watch the countdown, return stack and measured output period.'],
'05':['Two-byte counter','Observe low-byte wrap and high-byte increment.'],
'06':['Repeated addition','Watch the addend, remaining iterations and accumulator.'],
'07':['Pulse-width control','Measure high and low durations on GP0.'],
'08':['Event history','Toggle GP1; observe count and the actual output.'],
'09':['Frequency divider','Compare measured GP2 and GP0 frequencies.'],
'10':['Tone generator','Observe the electrical waveform and measured frequency.'],
'11':['Two-input AND','Change GP1 and GP3; compare actual GP0 with expected AND.'],
'12':['Event counter','Compare GP2 edges, RAM 10 and GP0.'],
'13':['Reaction instrument','Follow firmware state, cue, switch, timer and dedicated serial TX.'],
'counter':['BASIC counter','Watch the loop variable, total and actual decoded serial bytes.'],
'blink':['BASIC timed pulses','Observe measured output transitions.'],
'custom':['Live machine','Inspect actual instructions, registers, RAM and pin states without assuming what custom code does.']};
function choose(program,labs,meta,examples,contract){if(contract?.board==='reaction-v2')return '13';const signature=x=>x.map(i=>i.word).join(',');const sig=signature(program);for(const lab of labs)if(sig===signature(lab.words))return lab.id;if(meta){const s=meta.source.trim();for(const [key,id] of [['structured.bas','03'],['reactive','03'],['logic.bas','11'],['blink.bas','blink'],['counter.bas','counter']])if(examples[key]?.trim()===s)return id;}return 'custom';}
function wave(trace,pin){const edges=[];let prev=null;for(const [t,v] of trace){const bit=(v>>pin)&1;if(bit!==prev){edges.push([t,bit]);prev=bit;}}const rises=edges.filter(e=>e[1]===1);let period=null,high=null;if(rises.length>=2){const a=rises.at(-2)[0],b=rises.at(-1)[0],fall=edges.find(e=>e[0]>a&&e[0]<b&&e[1]===0);if(fall&&b>a){period=b-a;high=fall[0]-a;}}return {edges,period,high,hz:period?1e6/period:null,duty:period?100*high/period:null};}
function snapshot(cpu,id,meta,contract){const gpio=cpu.read(6),r=cpu.r,bit=i=>(gpio>>i)&1,output=i=>!(cpu.tris&(1<<i)),a=wave(cpu.trace,0),b=wave(cpu.trace,2);const cells=[];const add=(label,value,kind='number')=>cells.push({label,value,kind});const fmt=v=>v===null?'Not yet measured':v.toFixed(1);
switch(id){
case '01':add('GP0 LED',output(0)&&bit(0)?'ON':'OFF','signal');add('TRIS GP0',output(0)?'Output':'Input');break;
case '02':add('W',cpu.w,'byte');add('RAM 10',r[16],'byte');add('Carry',r[3]&1,'bit');add('Zero',(r[3]>>2)&1,'bit');break;
case '03':add('GP1 switch',bit(1),'bit');add('GP0 output',bit(0),'bit');break;
case '04':add('Delay RAM 10',r[16],'byte');add('Return stack depth',cpu.stack.length);add('GP0 period (µs)',a.period??'Not yet measured');break;
case '05':add('High byte RAM 11',r[17],'byte');add('Low byte RAM 10',r[16],'byte');add('Combined count',256*r[17]+r[16]);break;
case '06':add('Addend RAM 10',r[16],'byte');add('Iterations left RAM 11',r[17],'byte');add('Sum RAM 12',r[18],'byte');break;
case '07':add('High time (µs)',a.high??'Not yet measured');add('Low time (µs)',a.period===null?'Not yet measured':a.period-a.high);add('Duty cycle (%)',fmt(a.duty));break;
case '08':add('GP1 switch',bit(1),'bit');add('Events RAM 10',r[16],'byte');add('GP0 actual',bit(0),'bit');break;
case '09':add('Input GP2 (Hz)',fmt(b.hz));add('Output GP0 (Hz)',fmt(a.hz));add('Measured ratio',a.hz&&b.hz?(b.hz/a.hz).toFixed(2):'Not yet measured');break;
case '10':case 'blink':add('GP0',bit(0),'bit');add('Measured GP0 (Hz)',fmt(a.hz));add('Period (µs)',a.period??'Not yet measured');break;
case '11':add('GP1 switch',bit(1),'bit');add('GP3 switch',bit(3),'bit');add('Expected AND',bit(1)&bit(3),'bit');add('Actual GP0',bit(0),'bit');break;
case '12':add('GP2 clock',bit(2),'bit');add('Count RAM 10',r[16],'byte');add('GP0 low bit',bit(0),'bit');break;
case '13':{const state=r[contract.state],score=r[contract.score];add('Firmware state',({0:'READY',1:'ARMED / WAIT',2:'GO',3:'HIT',4:'FALSE START',5:'TIMEOUT',6:'SELF TEST'})[state]??state);add('Score ticks',score,'byte');add('Score × 10 (nominal ms)',score*10);add('GP0 LED',output(0)&&bit(0)?'ON':'OFF','signal');add('GP2 buzzer',output(2)&&!bit(2)?'ON':'OFF','signal');add('GP3 switch',bit(3),'bit');break;}
case 'counter':for(const v of meta?.variables||[])add(v.name,r[v.address],'byte');break;
default:add('W',cpu.w,'byte');add('STATUS',r[3],'byte');add('Return stack depth',cpu.stack.length);
}return {id,title:descriptions[id][0],description:descriptions[id][1],cells,pc:cpu.pc,next:cpu.p[cpu.pc]?.source||'Outside program',steps:cpu.steps,cycles:cpu.cycles,pins:Array.from({length:4},(_,i)=>({pin:i,input:!output(i),bit:bit(i)})),ram:Array.from(r).slice(16,32),wave:a,clock:b};}
const api={choose,snapshot,wave,descriptions};root.AtlasAnimation=api;if(typeof module!=='undefined')module.exports=api;
})(typeof globalThis!=='undefined'?globalThis:this);