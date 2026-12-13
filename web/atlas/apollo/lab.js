'use strict';
const $=id=>document.getElementById(id);
const links=[...$('stations').querySelectorAll('a')];
function route(scroll){
  const active=links.find(l=>l.hash===location.hash)||links[0];
  links.forEach(l=>{
    $(l.hash.slice(1)).hidden=l!==active;
    if(l===active)l.setAttribute('aria-current','page');else l.removeAttribute('aria-current');
  });
  const next=links[(links.indexOf(active)+1)%links.length];
  $('forward').href=next.hash;
  $('forward').textContent='Next · '+next.textContent+' →';
  if(scroll)$('stations').scrollIntoView();
}
window.addEventListener('hashchange',()=>route(true));
route(!!location.hash);
const bits=(x,n=3)=>x.toString(2).padStart(n,'0');
const nor=(...args)=>Number(!args.some(Boolean));
const abc=x=>[x>>2,(x>>1)&1,x&1];
const target=x=>nor(...abc(x));
function switches(id,n,change){
  const box=$(id).querySelector('.switches');
  const buttons=Array.from({length:n},(_,i)=>{
    const b=document.createElement('button');
    b.onclick=()=>change(1<<(n-i-1));
    box.append(b);return b;
  });
  return x=>buttons.forEach((b,i)=>{
    const val=bits(x,n)[i];
    b.textContent='ABC'[i]+' · '+val;
    b.setAttribute('aria-pressed',String(val==='1'));
  });
}
function table(id,head,rows,current){
  $(id).innerHTML='<table><thead><tr>'+head.map(t=>'<th scope="col">'+t+'</th>').join('')+'</tr></thead><tbody>'+
  rows.map((r,i)=>'<tr class="'+(current===i?'active':'')+'">'+r.map(v=>'<td>'+v+'</td>').join('')+'</tr>').join('')+'</tbody></table>';
}
const cases=[0,1,2,3,4,5,6,7],seen=new Set();
let gate=0;
const drawGate=switches('gate',3,mask=>{gate^=mask;showGate()});
function showGate(){
  drawGate(gate);seen.add(gate);
  abc(gate).forEach((v,i)=>$('wire'+i).style.stroke=v?'#ffbf62':'#93b4c2');
  $('lamp').style.fill=$('outwire').style.stroke=gate?'#557085':'#94ffb2';
  $('lamptext').textContent=bits(gate)+' → '+target(gate)+(gate?' · lamp off':' · lamp on');
  table('gateTable',['A','B','C','Lamp'],cases.map(x=>[...abc(x),seen.has(x)?target(x):'—']),gate);
  $('coverage').textContent=seen.size+' / 8 observed. '+(seen.size===8?'Which single row lights the lamp?':'Visit each blank row. 1 means closed.');
}
$('clearGate').onclick=()=>{seen.clear();gate=0;showGate()};showGate();
let pair=0;
const drawPair=switches('build',2,mask=>{pair^=mask;add()});
function add(){
  drawPair(pair);
  const [a,b]=[pair>>1,pair&1],na=nor(a),nb=nor(b),carry=nor(na,nb),none=nor(a,b),sum=nor(none,carry);
  $('result').textContent=a+' + '+b+' → '+carry+sum+' (binary)';
  table('adder',['Gate','Inputs','Output'],[['1 · NOT A','A, 0, 0',na],['2 · NOT B','B, 0, 0',nb],['3 · Carry','G1, G2, 0',carry],['4 · Neither','A, B, 0',none],['5 · Sum','G4, G3, 0',sum]]);
}
add();
let q=0;
function latch(s,r){
  if(s)q=1;if(r)q=0;
  $('memory').textContent='Set '+s+' · Reset '+r+'\nQ = NOR('+r+', '+(1-q)+', 0) = '+q+'\nQ̅ = NOR('+s+', '+q+', 0) = '+(1-q)+'\n'+(s||r?'Now press Release.':'Holding '+q);
}
$('setbit').onclick=()=>latch(1,0);$('resetbit').onclick=()=>latch(0,1);$('hold').onclick=()=>latch(0,0);latch(0,0);
const lamps=[...document.querySelectorAll('.lights span')];
let v='',n='',field='',monitor=false,testTimer;
function display(){
  $('verb').textContent=v.padEnd(2,'-');$('noun').textContent=n.padEnd(2,'-');
}
function readClock(){
  const ticks=Math.floor(performance.now()/10);
  $('regs').textContent=[Math.floor(ticks/360000),Math.floor(ticks/6000)%60,ticks%6000].map(x=>'+'+String(x).padStart(5,'0')).join('\n');
}
setInterval(()=>{if(monitor)readClock()},100);
function clearPanel(){
  clearTimeout(testTimer);testTimer=null;monitor=false;
  field=v=n='';display();$('prog').textContent='00';$('regs').textContent=' -----\n -----\n -----';
  lamps.forEach(l=>l.classList.remove('lit'));$('message').textContent='Ready · Enter a verb.';
}
function error(){
  monitor=false;lamps[0].classList.remove('lit');lamps[5].classList.add('lit');
  $('message').textContent='OPR ERR · Unsupported entry. Press RSET, then try VERB 35 ENTR.';
}
function key(k){
  if(k==='RSET'||k==='CLR'){clearPanel();return}
  if(testTimer||lamps[5].classList.contains('lit'))return;
  if(k==='VERB'){v=n='';field='v';monitor=false;lamps[0].classList.remove('lit')}
  else if(k==='NOUN'&&v.length===2){field='n';n=''}
  else if(k==='ENTR'){
    field='';
    if(v==='35'&&!n){
      lamps.forEach(l=>l.classList.add('lit'));
      $('prog').textContent=$('verb').textContent=$('noun').textContent='88';
      $('regs').textContent='+88888\n+88888\n+88888';$('message').textContent='Lamp test · all segments illuminated.';
      testTimer=setTimeout(clearPanel,4000);return;
    }
    if(n!=='36'||!['06','16'].includes(v))return error();
    monitor=v==='16';lamps[0].classList.toggle('lit',monitor);readClock();
    $('message').textContent=monitor?'Monitoring · hours / minutes / hundredths':'Snapshot · reading held. Try VERB 16 NOUN 36 ENTR.';return;
  }else if(/^\d$/.test(k)&&field==='v'&&v.length<2)v+=k;
  else if(/^\d$/.test(k)&&field==='n'&&n.length<2)n+=k;
  else return error();
  display();$('message').textContent=(field==='v'?'Verb ':'Noun ')+(field==='v'?v:n);
}
for(const k of 'VERB 7 8 9 CLR NOUN 4 5 6 RSET 0 1 2 3 ENTR'.split(' ')){
  const btn=document.createElement('button');btn.textContent=k;btn.onclick=()=>key(k);$('keys').append(btn);
}
clearPanel();
document.querySelectorAll('[data-answer]').forEach(b=>b.onclick=()=>{
  $('reason').textContent=['A second display can share the same failed computer. Which choice has its own computer and sensors?','Yes. The AGS had its own sensors and computer. DEDA was the crew interface. A backup for an abort had a narrower job than the primary landing system.','Radio carries messages. Which choice can calculate guidance on board independently?'][b.dataset.answer];
});
let weights,bias,steps,x,done;
function score(i){return abc(i).reduce((s,bit,j)=>s+bit*weights[j],bias)}
function predict(i){return Number(score(i)>=0)}
function count(){return cases.filter(i=>predict(i)===target(i)).length}
const drawModel=switches('learn',3,m=>{x^=m;render()});
function render(){
  drawModel(x);
  $('request').textContent=done?'Frozen · test every row':'Step '+(steps+1)+' · set ABC = '+bits(steps%8);
  $('model').textContent='Weights ['+weights.join(', ')+'] · bias '+bias+'\nScore '+score(x)+' → LED '+(predict(x)?'ON':'OFF');
  $('teach').disabled=$('next').disabled=$('auto').disabled=done;
  table('learnTable',['ABC','NOR','Score','LED','Match'],cases.map(i=>[bits(i),target(i),score(i),predict(i),predict(i)===target(i)?'Yes':'No']),x);
  $('accuracy').textContent='After '+steps+' examples · '+count()+'/8 correct. Highlight = current switches.';
}
function reset(){
  weights=[0,0,0];bias=steps=x=0;done=false;
  $('log').textContent='';$('explain').textContent='All scores begin at zero. How many rows light the lamp?';render();
}
function train(){
  if(done)return;
  if(x!==steps%8){$('explain').textContent='Set '+bits(steps%8)+' first. No update.';return}
  const y=predict(x),e=target(x)-y;
  weights=weights.map((w,i)=>w+e*abc(x)[i]);bias+=e;steps++;done=count()===8;
  $('explain').textContent='Step '+steps+' · '+bits(x)+' predicted '+y+', target '+target(x)+', error '+e+'. '+(done?'All eight agree. Try toggling each input.':e?'Compare the new scores across all rows.':'Correct. No weights changed.');
  $('log').textContent='#'+steps+' '+bits(x)+' e='+e+' w='+weights.join(',')+' b='+bias+' '+count()+'/8\n'+$('log').textContent;
  render();return e;
}
$('teach').onclick=train;$('auto').onclick=()=>{x=steps%8;render()};
$('next').onclick=()=>{for(let i=0;i<8&&!done;i++){x=steps%8;if(train())break}};
$('restart').onclick=reset;reset();
