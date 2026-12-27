const $=id=>document.getElementById(id);
const stages=[
 ['Fixed mass','What does constant acceleration look like?','Imagine a 1,000 kg vehicle in empty space with no gravity. Predict its speed at 40 and 80 seconds.'],
 ['Burn fuel','What changes when the tank empties?','Remove 10 kg each second. Compare acceleration at launch, 50 s and 80 s. Keep the engine setting fixed.'],
 ['Gravity','How much speed does gravity cost?','Subtract 9.81 m/s² every step. Predict the speed difference from stage 2 after 80 seconds.'],
 ['Dense air','Can a lighter rocket gain speed more slowly?','Keep sea-level air all the way up. Watch how quickly drag grows as speed rises.'],
 ['Thinner air','When does the air push hardest?','Air thins as the rocket climbs. Jump to Max Q, then to burnout. Which is still rising, pressure or speed?'],
 ['Local gravity','How precise is your prediction?','Gravity now weakens with height. Compare stage 5 with stage 6, then try the four time steps below.']
];
const fields=[['m','Mass','kg'],['a','Acceleration','m/s²'],['v','Speed','m/s'],['h','Altitude','m'],['D','Drag','N'],['q','Dynamic pressure','kPa']];
let stage=1,rows,peak,frame=0;
const fmt=(x,d=2)=>x.toLocaleString('en-US',{minimumFractionDigits:d,maximumFractionDigits:d});
const val=(r,k)=>k==='q'?r.q/1000:r[k];
stages.forEach(([title],i)=>{
 const b=document.createElement('button');
 b.textContent=(i+1)+' · '+title;
 b.onclick=()=>{stage=i+1;calculate()};
 $('stages').append(b);
});
function pause(){cancelAnimationFrame(frame);frame=0;$('play').textContent=+$('seek').value?'Replay / resume':'Launch'}
function calculate(){
 const time=rows?rows[+$('seek').value].t:0;
 pause();
 const T=+$('thrust').value,A=+$('area').value,dt=+$('step').value;
 ({rows,peak}=flight(stage,dt,T,A));
 [...$('stages').children].forEach((b,i)=>b.setAttribute('aria-pressed',i+1===stage));
 $('area').disabled=stage<4;
 $('question').textContent=stages[stage-1][1];
 $('prompt').textContent=stages[stage-1][2];
 $('seek').max=rows.length-1;
 $('maxq').disabled=stage<4;
 $('plots').innerHTML=fields.map(([k,label,unit])=>{
   let top=0,points=[];
   for(const r of rows)top=Math.max(top,val(r,k));
   for(let j=0;j<=300;j++){
     const r=rows[Math.round(j*(rows.length-1)/300)];
     points.push(j+','+(78-58*val(r,k)/(top||1)));
   }
   return '<figure><figcaption>'+label+' <output id="out'+k+'"></output></figcaption><svg viewBox="0 0 300 82" preserveAspectRatio="none" aria-hidden="true"><path d="M0 20H300M0 49H300M0 78H300M150 20V78" stroke="#dbe4eb"/><text x="3" y="14" fill="#46617a" font-size="13">'+fmt(top,2)+' '+unit+'</text><polygon points="0,78 '+points.join(' ')+' 300,78" fill="#00948b" opacity=".11"/><polyline points="'+points.join(' ')+'" fill="none" stroke="#007870" stroke-width="2.8"/><path id="line'+k+'" stroke="#dc530e" stroke-width="4"/></svg></figure>';
 }).join('');
 $('check').hidden=stage!==6;
 if(stage===6){
   const steps=[1,.1,.01,.001],heights=steps.map(d=>d===dt?rows.at(-1).h:flight(6,d,T,A).rows.at(-1).h);
   $('results').innerHTML=steps.map((d,i)=>'<tr><td>'+d+'</td><td>'+fmt(heights[i])+'</td><td>'+fmt(Math.abs(heights[i]-heights[3]))+'</td></tr>').join('');
 }
 show(Math.round(time/dt));
}
function show(i){
 $('seek').value=i;
 const r=rows[i],n=rows[i+1],dt=+$('step').value;
 $('time').textContent=r.t.toFixed(3)+' s';
 $('seek').setAttribute('aria-valuetext',$('time').textContent);
 if(!frame)$('play').textContent=!i?'Launch':n?'Resume':'Replay';
 for(const [k,,u] of fields){
   $('out'+k).textContent=fmt(val(r,k),2)+' '+u;
   $('line'+k).setAttribute('d','M'+(300*r.t/80)+' 0V82');
 }
 $('stats').textContent='Air density '+fmt(r.rho,5)+' kg/m³  ·  Gravity '+fmt(r.g,4)+' m/s²  ·  '+(stage<4?'Vacuum':'Max Q at '+rows[peak].t.toFixed(3)+' s')+(n?'':'  ·  End of burn');
 $('mathrow').textContent='Acceleration ≈ ('+$('thrust').value+' − '+fmt(r.D)+') / '+fmt(r.m)+' − '+fmt(r.g,4)+' = '+fmt(r.a,4)+' m/s².';
 $('next').textContent=n?'Next speed ≈ '+fmt(r.v,4)+' + '+fmt(r.a,4)+' × '+dt+' ≈ '+fmt(n.v,4)+' m/s. Next height ≈ '+fmt(r.h,4)+' + '+fmt(r.v,4)+' × '+dt+' ≈ '+fmt(n.h,4)+' m.':'Burn complete. Move back one step to see the last update.';
}
$('play').onclick=()=>{
 if(frame){pause();show(+$('seek').value);return}
 if(+$('seek').value===rows.length-1)show(0);
 const start=performance.now(),offset=rows[+$('seek').value].t;
 $('play').textContent='Pause';
 function tick(now){
  const i=Math.min(rows.length-1,Math.max(0,Math.round((offset+(now-start)/100)/+$('step').value)));
  if(i===rows.length-1)pause();else frame=requestAnimationFrame(tick);
  show(i);
 }
 frame=requestAnimationFrame(tick);
};
$('seek').oninput=()=>{pause();show(+$('seek').value)};
$('start').onclick=()=>{pause();show(0)};
$('end').onclick=()=>{pause();show(rows.length-1)};
$('maxq').onclick=()=>{pause();show(peak)};
for(const k of ['step','area','thrust'])$(k).onchange=calculate;
$('reset').onclick=()=>{for(const k of ['step','area','thrust'])$(k).selectedIndex=k==='step'?2:1;calculate();pause();show(0)};
$('csv').onclick=()=>{
 const lines=['time_s,mass_kg,accel_m_s2,speed_m_s,height_m,drag_N,q_Pa,density_kg_m3,gravity_m_s2'];
 for(const r of rows)lines.push([r.t,r.m,r.a,r.v,r.h,r.D,r.q,r.rho,r.g].join(','));
 const link=document.createElement('a');
 link.href=URL.createObjectURL(new Blob([lines.join('\n')],{type:'text/csv'}));
 link.download='stage-'+stage+'-'+$('thrust').value+'N-'+$('area').value+'m2-'+$('step').value+'s.csv';
 link.click();setTimeout(()=>URL.revokeObjectURL(link.href),30000);
};
calculate();
