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

// Reaction capstone: deterministic externally driven GPIO clock.
function reactionRig(){
  const c=new CPU(assemble(LABS[12].source));let input=0;
  const apply=()=>{c.input=input;c.run(100)};
  const pulse=b=>{input|=1<<b;apply();input&=~(1<<b);apply()};
  const tick=()=>{input&=~4;apply();input|=4;apply();input&=~4;apply()};
  apply();return {c,pulse,tick};
}
let g=reactionRig();
for(let i=0;i<17;i++)g.tick();
g.pulse(3);assert.equal(g.c.r[19],1);assert.equal(g.c.r[18],97);
for(let i=0;i<96;i++)g.tick();assert.equal(g.c.r[19],1);
g.tick();assert.equal(g.c.r[19],2);assert.equal(g.c.read(6)&1,1);
for(let i=0;i<23;i++)g.tick();
g.pulse(1);assert.equal(g.c.r[19],3);assert.equal(g.c.r[17],23);assert.equal(g.c.read(6)&1,0);
g.pulse(3);assert.equal(g.c.r[19],1);g.pulse(1);assert.equal(g.c.r[19],4);
g.pulse(3);for(let i=0;g.c.r[19]===1&&i<210;i++)g.tick();assert.equal(g.c.r[19],2);
for(let i=0;i<250;i++)g.tick();assert.equal(g.c.r[19],5);assert.equal(g.c.r[17],250);
assert.equal(assemble(LABS[12].source).length,61);
console.log('PASS: 13 labs, including capstone cue, reaction score, restart, false start and timeout');
