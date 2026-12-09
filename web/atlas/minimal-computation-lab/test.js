const assert=require('node:assert/strict');
const {assemble,CPU,LABS}=require('./core.js');
function make(i){const l=LABS[i],c=new CPU(assemble(l.source));c.clockHz=l.clock||0;return c;}
for(let i=0;i<LABS.length;i++){let c=make(i);c.run(LABS[i].steps);assert.ok(c.steps>0);assert.ok(c.p.every(x=>x.word>=0&&x.word<=4095));console.log(LABS[i].id,LABS[i].name,c.p.length,c.cycles);}
assert.equal(assemble('MOVLW 42')[0].word,0xc2a);
assert.throws(()=>assemble('MOVLW 256'));assert.throws(()=>assemble('GOTO UNKNOWN'));assert.throws(()=>assemble('NOP\n'.repeat(256)));
let c=make(0);c.run(10);assert.equal(c.read(6)&1,1);
c=make(1);c.run(12);assert.equal(c.r[16],0);assert.equal(c.r[3]&7,7);
c=make(2);c.input=2;c.run(25);assert.equal(c.read(6)&1,1);c.input=0;c.run(25);assert.equal(c.read(6)&1,0);
c=make(3);c.run(300);assert.ok(c.edges.length>=6);
c=make(4);c.run(1100);assert.equal(c.r[17],1);
c=make(5);c.run(65);assert.equal(c.r[18],63);
c=make(6);c.run(500);assert.ok(c.edges.length>10);
c=make(7);for(let i=1;i<=4;i++){c.input=2;c.run(30);assert.equal(c.read(6)&1,i%4===0?1:0);c.input=0;c.run(30);}
c=make(8);c.run(1200);assert.equal(c.edges.length,4);
c=make(9);c.run(3500);assert.ok(c.edges.length>10);
c=make(10);for(const v of [0,2,8,10,0]){c.input=v;c.run(50);const k=c.edges.length;c.run(50);assert.equal(c.read(6)&1,v===10?1:0);assert.equal(c.edges.length,k);}
c=make(11);c.run(2500);assert.equal(c.r[16],8);

// Single-button capstone: actual internal instruction-cycle timing.
function advance(c,n){const target=c.cycles+n;while(c.cycles<target)c.step();}
function until(c,fn,max=3000000){const end=c.cycles+max;while(!fn()&&c.cycles<end)c.step();assert.ok(fn(),'state reached');}
c=make(12);for(let i=0;i<4;i++){c.step();if(!(c.tris&4))assert.equal(c.read(6)&4,4,'No buzzer pulse at startup');}advance(c,100);assert.equal(c.r[19],6);assert.equal(c.read(6)&5,1);const bootAt=c.cycles;until(c,()=>c.r[19]===0);assert.ok(c.cycles-bootAt>99000&&c.cycles-bootAt<101000);assert.equal(c.read(6)&5,4);assert.equal(c.r[17],0);advance(c,100);c.input=8;until(c,()=>c.r[19]===1);
advance(c,20000);assert.equal(c.r[19],1);assert.equal(c.read(6)&5,4);
c.input=0;const released=c.cycles;until(c,()=>c.r[19]===2);
assert.ok(c.cycles-released>=799000&&c.cycles-released<2080000);
assert.equal(c.read(6)&5,1);advance(c,230000);c.input=8;until(c,()=>c.r[19]===3);
advance(c,20);assert.equal(c.r[17],23);assert.equal(c.read(6)&5,4);
c.input=0;advance(c,30000);c.input=8;until(c,()=>c.r[19]===1);c.input=0;
advance(c,20000);c.input=8;until(c,()=>c.r[19]===4);
c.input=0;advance(c,30000);c.input=8;until(c,()=>c.r[19]===1);c.input=0;
until(c,()=>c.r[19]===2);until(c,()=>c.r[19]===5);assert.equal(c.r[17],250);
console.log('PASS: 13 labs, single-button start/release, cue, hit, restart, false start, timeout');

const {compileAtlasBasic}=require('./atlas-basic.js');
const fs=require('node:fs'),path=require('node:path');
const bas=n=>fs.readFileSync(path.join(__dirname,n),'utf8');
assert.equal(compileAtlasBasic(bas('reaction.bas')),LABS[12].source);
let b=new CPU(assemble(compileAtlasBasic(bas('reactive.bas'))));
b.run(30);assert.equal(b.read(6)&1,0);b.input=2;b.run(30);assert.equal(b.read(6)&1,1);b.input=0;b.run(30);assert.equal(b.read(6)&1,0);
assert.throws(()=>compileAtlasBasic('#chip 10F200, 4\nPRINT 1'));
console.log('PASS: BASIC compilation, reaction capstone identity, reactive GPIO, unsupported syntax');

const {AtlasSerialReceiver}=require('./serial.js');
const rx=new AtlasSerialReceiver(1);c=make(12);advance(c,110000);c.input=8;until(c,()=>c.r[19]===1);c.input=0;until(c,()=>c.r[19]===2);rx.scan(c.trace,c.cycles);advance(c,230000);c.input=8;until(c,()=>c.r[19]===3);c.input=0;advance(c,30000);rx.scan(c.trace,c.cycles);
assert.equal(c.read(6)&4,4,'Buzzer off after serial');assert.equal(rx.messages[0]?.raw,'R,3,0230\r\n');assert.equal(rx.messages[0].ms,230);
c.input=8;until(c,()=>c.r[19]===1);c.input=0;advance(c,23000);c.input=8;until(c,()=>c.r[19]===4);c.input=0;advance(c,30000);rx.scan(c.trace,c.cycles);assert.equal(c.read(6)&4,4,'Buzzer off after false start');assert.equal(rx.messages[1]?.raw,'R,4,0000\r\n');assert.equal(rx.messages[1].ms,null);
c.input=8;until(c,()=>c.r[19]===1);c.input=0;until(c,()=>c.r[19]===2);until(c,()=>c.r[19]===5);advance(c,30000);rx.scan(c.trace,c.cycles);assert.equal(c.read(6)&4,4,'Buzzer off after timeout');assert.equal(rx.messages[2]?.raw,'R,5,2500\r\n');
console.log('PASS: actual GP1 serial waveform, ASCII hit/false start/timeout');

const {ReactionDriver}=require('./reaction-driver.js');
for(const wanted of [100,230,410,650,1400,2400]){
 const target=make(12);advance(target,100);const startup=new ReactionDriver(target,0);assert.equal(startup.press(0),false);advance(target,110000);
 const driver=new ReactionDriver(target,0),wire=new AtlasSerialReceiver(1);
 assert.ok(driver.press(0));let now=0;
 while(driver.state!==2&&now<3000){now+=10;assert.ok(driver.advance(now));}
 assert.equal(driver.state,2);const cue=now;
 while(now+7<cue+wanted){now+=7;assert.ok(driver.advance(now));}
 now=cue+wanted;assert.ok(driver.press(now));assert.equal(driver.state,3);
 const result=target.r[17]*10;assert.ok(Math.abs(result-wanted)<=10);
 for(let i=0;i<5;i++){now+=10;assert.ok(driver.advance(now));}
 wire.scan(target.trace,target.cycles);assert.equal(wire.messages[0]?.ms,result);
}
console.log('PASS: browser-style button input and serial scores at six reaction delays');

let q=new CPU(assemble(compileAtlasBasic(bas('structured.bas'))));q.run(50);assert.equal(q.read(6)&1,0);q.input=2;q.run(50);assert.equal(q.read(6)&1,1);q.input=0;q.run(50);assert.equal(q.read(6)&1,0);
q=new CPU(assemble(compileAtlasBasic(bas('counter.bas'))));q.run(30000);assert.equal(q.r[17],55);const general=new AtlasSerialReceiver();general.scan(q.trace,q.cycles);assert.equal(general.raw,'Sum=055\r\n');
q=new CPU(assemble(compileAtlasBasic(bas('blink.bas'))));q.run(450000);assert.equal(q.edges.length,6);assert.ok(Math.abs(q.edges[1][0]-q.edges[0][0]-100000)<500);
q=new CPU(assemble(compileAtlasBasic(bas('logic.bas'))));for(const input of [0,2,8,10,0]){q.input=input;q.run(60);assert.equal(q.read(6)&1,input===10?1:0);const k=q.edges.length;q.run(100);assert.equal(q.edges.length,k);}
q=new CPU(assemble(compileAtlasBasic('#chip 10F200, 4\nDim I As Byte\nDim N As Byte\nN=0\nFor I=254 To 255\n N=N+1\nNext I\nFor I=1 To 0 Step -1\n N=N+1\nNext I\nRepeat 0\n N=N+1\nEnd Repeat\nEnd\n')));q.run(1000);assert.equal(q.r[17],4);
q=new CPU(assemble(compileAtlasBasic('#chip 10F200, 4\nDim A As Byte\nDim B As Byte\nA=3\nB=0\nWhile A > 0\nB=B+A\nA=A-1\nWend\nIf B >= 6 Then\nB=B XOR 3\nElse\nB=0\nEnd If\nEnd\n')));q.run(1000);assert.equal(q.r[17],5);
q=new CPU(assemble(compileAtlasBasic('#chip 10F200, 4\nDir GPIO.0 Out\nDir GPIO.1 In\nWait Until GPIO.1 = On\nSet GPIO.0 On\nEnd\n')));q.run(30);assert.equal(q.read(6)&1,0);q.input=2;q.run(30);assert.equal(q.read(6)&1,1);
assert.throws(()=>compileAtlasBasic('#chip 10F200, 4\nDo\nEnd\n'));
console.log('PASS: structured BASIC, aliases, loop bounds, timed GPIO, stable AND, ASCII PRINT, conditional WAIT, invalid block rejection');

const {compileAtlasBasicDetailed}=require('./atlas-basic.js');
const {lineAt,sourceStep,addresses,sourceBreakpoints}=require('./basic-debug-core.js');
for(const name of ['structured.bas','blink.bas','counter.bas','logic.bas','reaction.bas','reactive.bas']){
 const meta=compileAtlasBasicDetailed(bas(name));const words=assemble(meta.asm);assert.equal(meta.map.length,words.length);assert.equal(meta.asm,compileAtlasBasic(bas(name)));assert.equal(meta.map[0],0);assert.ok(meta.map.every(l=>l>=0&&l<=meta.source.split('\n').length));
}
const meta=compileAtlasBasicDetailed('#chip 10F200, 4\nDim A As Byte\nDim B As Byte\nA=7\nB=A+3\nEnd\n');
let dbgCPU=new CPU(assemble(meta.asm));assert.equal(meta.variables[0].address,16);assert.equal(lineAt(dbgCPU,meta),0);let step=sourceStep(dbgCPU,meta);assert.equal(step.steps,3);assert.equal(step.line,4);step=sourceStep(dbgCPU,meta);assert.equal(dbgCPU.r[16],7);assert.equal(step.line,5);step=sourceStep(dbgCPU,meta);assert.equal(dbgCPU.r[17],10);assert.equal(step.line,6);assert.equal(sourceStep(dbgCPU,meta).reason,'repeat');
assert.ok(addresses(meta,5).length>1);assert.equal(sourceBreakpoints(meta,5).length,1);
const serialMeta=compileAtlasBasicDetailed(bas('counter.bas'));dbgCPU=new CPU(assemble(serialMeta.asm));let inherited=false;for(let i=0;i<30000;i++){if(serialMeta.map[dbgCPU.pc]===0&&dbgCPU.stack.length&&lineAt(dbgCPU,serialMeta)>0){inherited=true;break;}dbgCPU.step();}assert.ok(inherited,'UART helper inherits caller');
dbgCPU=new CPU(assemble(meta.asm));const bp=new Set(sourceBreakpoints(meta,4));assert.equal(sourceStep(dbgCPU,meta,100000,bp).reason,'breakpoint');
console.log('PASS: BASIC maps for six programs; source stepping, watch addresses, breakpoints and UART caller attribution');

const {identity,fromBasic}=require('./live-program.js');
const changed=compileAtlasBasicDetailed(bas('reaction.bas').replace('DelayTicks = DelayTicks + 80','DelayTicks = DelayTicks + 10').replace('If Score <> 250','If Score <> 20').replace('Dim Seed As Byte','Dim Extra As Byte\nDim Seed As Byte'));
const changedWords=assemble(changed.asm),contract=fromBasic(changed);
assert.ok(identity(changedWords)!==identity(assemble(LABS[12].source)));
assert.equal(contract.state,20);assert.equal(contract.score,18);
const modified=new CPU(changedWords);modified.run(100);const live=new ReactionDriver(modified,0,contract.state);let time=0;
while(live.state===6&&time<200){time+=10;live.advance(time);}assert.equal(live.state,0);live.press(time);assert.equal(live.state,1);
while(live.state!==2&&time<2500){time+=10;live.advance(time);}assert.equal(live.state,2);const cueAt=time;
while(live.state===2&&time<cueAt+500){time+=10;live.advance(time);}assert.equal(live.state,5);
for(let j=0;j<5;j++){time+=10;live.advance(time);}const modifiedWire=new AtlasSerialReceiver(1);modifiedWire.scan(modified.trace,modified.cycles);assert.equal(modifiedWire.messages.at(-1)?.raw,'R,5,0200\r\n');
console.log('PASS: edited BASIC firmware, shifted STATE/SCORE addresses, changed timeout, genuine UART report and distinct executable identity');


// Project-workbench independent deterministic tests.
const {validateProject,parseTests,runTests}=require('./project-core.js');
const projectCases=parseTests('Low,0,100,GP0,0\nHigh,2,100,GP0,1\nDeliberate failure,0,100,GP0,1');
const projectResults=runTests(assemble(LABS[2].source),projectCases,CPU,AtlasSerialReceiver);
assert.equal(projectResults.map(x=>x.pass).join(','),'true,true,false');
const arithmeticResults=runTests(assemble(LABS[1].source),parseTests('Wrap,0,12,RAM:0x10,0\nCarry,0,12,C,1\nZero,0,12,Z,1'),CPU,AtlasSerialReceiver);
assert.ok(arithmeticResults.every(x=>x.pass));
const printResults=runTests(assemble(compileAtlasBasic(bas('counter.bas'))),parseTests('Sum,0,30000,RAM:0x11,55\nSerial,0,30000,UART,Sum=055'),CPU,AtlasSerialReceiver);
assert.ok(printResults.every(x=>x.pass));
const projectFile=validateProject({format:'atlas-pic-project-v1',name:'Switch',language:'asm',source:LABS[2].source,contract:null,tests:'Low,0,100,GP0,0'});
assert.equal(JSON.stringify(validateProject(JSON.parse(JSON.stringify(projectFile)))),JSON.stringify(projectFile));
assert.throws(()=>parseTests('bad,0,100001,W,0'));
assert.throws(()=>validateProject({format:'atlas-pic-project-v1',language:'asm',source:'NOP',contract:{state:19,score:19}}));
console.log('PASS: project round-trip, test limits, GPIO positive/negative tests, carry/zero and UART tests');

const {state:reactionBoardState,markup:reactionBoardMarkup}=require('./reaction-circuit.js');
const schematicCpu=new CPU(assemble(LABS[12].source));
assert.equal(reactionBoardState(schematicCpu).led,false);
assert.equal(reactionBoardState(schematicCpu).buzzer,false);
schematicCpu.tris=8;schematicCpu.r[6]=1;schematicCpu.input=8;
assert.equal(reactionBoardState(schematicCpu).led,true);assert.equal(reactionBoardState(schematicCpu).buzzer,true);assert.equal(reactionBoardState(schematicCpu).switchClosed,true);assert.equal(reactionBoardState(schematicCpu).gp0,1);
schematicCpu.r[6]=4;schematicCpu.input=0;assert.equal(reactionBoardState(schematicCpu).led,false);assert.equal(reactionBoardState(schematicCpu).buzzer,false);assert.equal(reactionBoardState(schematicCpu).switchClosed,false);
assert.equal((reactionBoardMarkup.match(/data-rc-switch=/g)||[]).length,1);
assert.equal((reactionBoardMarkup.match(/data-rc-lamp="led"/g)||[]).length,1);
assert.equal((reactionBoardMarkup.match(/data-rc-lamp="buzzer"/g)||[]).length,1);
assert.ok(reactionBoardMarkup.includes('RX ← GP1 TX'));
console.log('PASS: canonical board, single SPST, active-low buzzer, dedicated LED and TX, real GPIO states');

const dedicated=compileAtlasBasicDetailed(bas('reaction.bas'));
assert.equal(dedicated.txPin,1);
assert.equal(fromBasic(dedicated).board,'reaction-v2');
assert.equal(compileAtlasBasicDetailed(bas('counter.bas')).txPin,0);
assert.throws(()=>compileAtlasBasic('#chip 10F200, 4\n#serialpin 3\nDir GPIO.3 In\nPrint "X"'));
assert.throws(()=>compileAtlasBasic('#chip 10F200, 4\n#serialpin 1\nDir GPIO.0 Out\nPrint "X"'));
const isolated=new CPU(assemble(dedicated.asm));advance(isolated,110000);assert.equal(isolated.tris,8);isolated.input=8;until(isolated,()=>isolated.r[19]===1);isolated.input=0;until(isolated,()=>isolated.r[19]===2);advance(isolated,230000);isolated.input=8;until(isolated,()=>isolated.r[19]===3);isolated.input=0;advance(isolated,20);const serialStart=isolated.cycles;advance(isolated,30000);const separateRx=new AtlasSerialReceiver(1);separateRx.scan(isolated.trace,isolated.cycles);assert.equal(separateRx.messages[0]?.raw,'R,3,0230\r\n');assert.ok(!isolated.edges.some(([time,level])=>time>serialStart&&level===1),'LED stays off while GP1 transmits');
console.log('PASS: dedicated GP1 UART, input-only GP3 SPST, no LED flicker; GP0 UART compatibility');

const {asmMetadata,sourceFile,exportSource}=require('./project-core.js');
const testASM='; comment\nSTART: MOVLW 14\n\nTRIS GPIO\nBSF GPIO,0\nHOLD: GOTO HOLD\n';
const testWords=assemble(testASM),asmMap=asmMetadata(testASM,testWords);
assert.equal(asmMap.map.join(','),'2,4,5,6');assert.equal(asmMap.variables.length,16);
assert.equal(sourceBreakpoints(asmMap,5).join(','),'2');
const asmCPU=new CPU(testWords);assert.equal(lineAt(asmCPU,asmMap),2);asmCPU.step();assert.equal(lineAt(asmCPU,asmMap),4);
assert.throws(()=>assemble('NOP\nBROKEN'),/ASM line 2/);
const basicFile=sourceFile('my-program.bas',bas('structured.bas'));assert.equal(basicFile.language,'basic');assert.equal(exportSource(basicFile).source,bas('structured.bas'));
const asmFile=sourceFile('led.asm',testASM);assert.equal(asmFile.language,'asm');assert.equal(exportSource(asmFile).source,testASM);
const capFile=exportSource({...asmFile,source:LABS[12].source,contract:{state:19,score:17,board:'reaction-v2'}});assert.equal(sourceFile(capFile.name,capFile.source).contract.board,'reaction-v2');
assert.equal(assemble(capFile.source).map(x=>x.word).join(','),assemble(LABS[12].source).map(x=>x.word).join(','));
console.log('PASS: local BASIC/ASM source round trips, ASM source-line maps and breakpoints, reaction metadata preserved');

const {circuitContext}=require('./live-program.js');
assert.equal(circuitContext({loaded:{board:'reaction-v2'}}).live,true);
assert.equal(circuitContext({game:true}).preview,true);
assert.equal(circuitContext({draft:true,pending:true}).reaction,true);
assert.equal(circuitContext({draft:true,pending:true,loaded:{board:'reaction-v2'}}).live,false);
assert.equal(circuitContext({loaded:null,draft:false}).reaction,false);
console.log('PASS: reaction circuit selection is fixed at reset and previews pending reaction source without claiming live operation');

const {choose:chooseAnimation,snapshot:animationSnapshot,wave:animationWave}=require('./animation-core.js');
const animationLabs=LABS.map(l=>({...l,words:assemble(l.source)}));
for(const lab of animationLabs){const a=new CPU(lab.words);a.clockHz=lab.clock||0;a.run(lab.steps);const profile=lab.id==='13'?{state:19,score:17,board:'reaction-v2'}:null;assert.equal(chooseAnimation(lab.words,animationLabs,null,{},profile),lab.id);assert.equal(animationSnapshot(a,lab.id,null,profile).cells.length>0,true);}
const av=new CPU(animationLabs[1].words);av.run(4);assert.equal(animationSnapshot(av,'02').cells.find(x=>x.label==='RAM 10').value,0);
assert.equal(animationWave([[0,0],[5,1],[10,0],[15,1]],0).duty,50);
assert.equal(chooseAnimation(assemble('NOP\nGOTO 0'),animationLabs,null,{},null),'custom');
console.log('PASS: all 13 animation views use actual CPU state; measured duty and custom fallback');
