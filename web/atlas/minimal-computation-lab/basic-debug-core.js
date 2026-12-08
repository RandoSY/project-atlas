/* Source mapping helpers; the PIC CPU remains the only execution engine. */
(function(root){
'use strict';
function lineAt(cpu,meta){const direct=meta.map[cpu.pc]||0;if(direct)return direct;
 // Compiler UART helper routines inherit the calling BASIC statement through the PIC stack.
 for(let i=cpu.stack.length-1;i>=0;i--){const n=meta.map[cpu.stack[i]-1]||0;if(n)return n;}return 0;}
function sourceStep(cpu,meta,limit=100000,stops=new Set()){
 const start=cpu.pc,line=lineAt(cpu,meta),steps=cpu.steps,cycles=cpu.cycles;let reason='line';
 do{cpu.step();if(stops.has(cpu.pc)){reason='breakpoint';break;}if(lineAt(cpu,meta)!==line)break;if(cpu.pc===start){reason='repeat';break;}if(cpu.steps-steps>=limit){reason='budget';break;}}while(true);
 return {reason,steps:cpu.steps-steps,cycles:cpu.cycles-cycles,line:lineAt(cpu,meta)};
}
function addresses(meta,line){const out=[];for(let i=0;i<meta.map.length;i++)if(meta.map[i]===line)out.push(i);return out;}
function sourceBreakpoints(meta,line){return addresses(meta,line).filter(a=>a===0||meta.map[a-1]!==line);}
root.AtlasBasicDebug={lineAt,sourceStep,addresses,sourceBreakpoints};
if(typeof module!=='undefined')module.exports=root.AtlasBasicDebug;
})(typeof globalThis!=='undefined'?globalThis:this);