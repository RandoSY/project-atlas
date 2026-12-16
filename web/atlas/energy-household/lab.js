'use strict';
const $=id=>document.getElementById(id), n=id=>Number($(id).value);
const money=x=>'$'+x.toFixed(2), fmt=x=>x.toFixed(2);
function fields(group,rows){
  $(group).innerHTML=rows.map(([id,label,value,max,min=0])=>'<label id="field-'+id+'">'+label+'<input required type="number" step="any" id="'+id+'" min="'+min+'" max="'+max+'" value="'+value+'"></label>').join('');
}
fields('travel',[['miles','Distance (mi)',30,180],['mpg','Miles per gallon',25,150,1],['wall','Wall kWh / mi',0.3,.9,.05]]);
fields('climate',[['inside','Indoor °C',20,30,5],['outside','Outdoor °C',10,45,-40],['loss','Heat loss (W/°C)',200,900,1],['cop','Heating COP',2.4,6,1],['lights','All lamps (W)',90,3000],['hours','Hours lit from 6 pm',5,12]]);
fields('power',[['other','Other use (kWh)',13.5,100],['kw','Solar array (kW)',4,30],['sun','Full-sun hours',4,7],['rate','Grid $ / kWh',.16,5],['gas','Fuel $ / gallon',3.2,20]]);
fields('solar',[['fixed','Fixed output (Wh)',.8,1e6],['tracked','Tracked output (Wh)',.95,1e6],['controls','Extra controls (Wh)',.18,1e6]]);
fields('route',[['a','Separate errands (m)',14,1e5,.001],['wa','Separate energy (Wh)',.028,1e4],['b','Combined loop (m)',12,1e5,.001],['wb','Loop energy (Wh)',.026,1e4]]);
const inputs=()=>Object.fromEntries([...$('settings').querySelectorAll('input,select')].map(e=>[e.id,e.id==='car'?e.value:Number(e.value)]));
function model(p){
  const ev=p.car==='Electric', gallons=ev?0:p.miles/p.mpg, fuel=gallons*33.7;
  const charge=ev?p.miles*p.wall:0, heating=p.loss*Math.max(0,p.inside-p.outside)*24/1000/p.cop;
  const light=p.lights*p.hours/1000;
  const hours=Array.from({length:24},(_,h)=>h);
  const sun=hours.map(h=>Math.max(0,Math.sin((h-5.5)*Math.PI/12)));
  const norm=sun.reduce((x,y)=>x+y);
  const rows=hours.map(h=>{
    const lighting=p.lights/1000*Math.min(1,Math.max(0,p.hours-(h+6)%24));
    const car=Math.max(0,Math.min(7.2,charge-7.2*((h-p.plug+24)%24)));
    const load=heating/24+lighting+p.other/24+car, pv=p.kw*p.sun*sun[h]/norm;
    return {hour:h,heat:heating/24,lighting,other:p.other/24,car,load,pv,grid:Math.max(0,load-pv),surplus:Math.max(0,pv-load)};
  });
  const sum=k=>rows.reduce((total,r)=>total+r[k],0);
  return {p,rows,uses:{Travel:fuel+charge,Heating:heating,Lighting:light,Other:p.other},gallons,grid:sum('grid'),surplus:sum('surplus'),demand:sum('load')+fuel,bought:sum('grid')+fuel,cost:sum('grid')*p.rate+gallons*p.gas};
}
let base,day;
function display(){
  const ev=$('car').value==='Electric';
  $('when').hidden=$('field-wall').hidden=!ev;
  $('field-mpg').hidden=ev;
  $('mpg').disabled=ev; $('wall').disabled=!ev;
  const valid=$('settings').checkValidity();
  $('save').disabled=$('csv').disabled=!valid;
  if(!valid){$('compare').textContent='Last valid results shown. Correct the highlighted inputs.';return;}
  day=model(inputs());base??=day;
  $('values').innerHTML=[['Energy used',fmt(day.demand)+' kWh'],['Purchased',fmt(day.bought)+' kWh'],['Daily cost',money(day.cost)]].map(([a,b])=>'<div>'+a+'<strong>'+b+'</strong></div>').join('');
  const max=Math.max(...Object.values(day.uses),1);
  $('bars').innerHTML=Object.entries(day.uses).map(([a,b])=>'<div class="row"><span>'+a+'</span><i style="width:'+100*b/max+'%"></i><b>'+fmt(b)+'</b></div>').join('');
  const delta=day.cost-base.cost;
  $('compare').textContent='Baseline '+money(base.cost)+' · '+fmt(base.bought)+' kWh purchased. Now '+money(Math.abs(delta))+(delta>0?' more':' less')+(base.cost?' ('+(delta*100/base.cost).toFixed(1)+'%)':'')+' and '+fmt(Math.abs(day.bought-base.bought))+' kWh '+(day.bought>base.bought?'more.':'less.');
  $('balance').textContent=fmt(day.grid)+' kWh imported · '+fmt(day.surplus)+' kWh exported · '+fmt(day.gallons)+' gallons purchased';
  chart();
}
function chart(){
  const max=Math.ceil(Math.max(1,...day.rows.flatMap(r=>[r.pv,r.load])));
  let s='<rect x="'+(43+21*n('hour'))+'" width="21" y="10" height="119" fill="#f5e1a8"/>';
  for(let i=0;i<=2;i++)s+='<path d="M43 '+(129-58*i)+'h504" stroke="#cedbd6"/><text x="2" y="'+(133-58*i)+'">'+(max*i/2)+'</text>';
  day.rows.forEach((r,h)=>{
    for(const [k,dx,c] of [['load',2,'#17484d'],['pv',10,'#d67a2a']]){
      let height=116*r[k]/max;
      s+='<rect x="'+(43+21*h+dx)+'" y="'+(129-height)+'" width="8" height="'+height+'" fill="'+c+'"/>';
    }
    if(h%4===0)s+='<text x="'+(43+21*h)+'" y="151">'+h+':00</text>';
  });
  $('plot').innerHTML=s;
  const r=day.rows[n('hour')];
  $('clock').value=r.hour+':00';
  $('reading').textContent='This hour · '+fmt(r.load)+' kWh needed, '+fmt(r.pv)+' solar, '+fmt(r.grid)+' grid, '+fmt(r.surplus)+' surplus.';
}
$('settings').oninput=display;
$('car').onchange=()=>{if($('car').value!=='Electric')$('mpg').value=$('car').value==='Hybrid'?50:25;display()};
$('hour').oninput=chart;
$('reset').onclick=()=>{$('settings').reset();$('hour').value=12;base=null;display()};
$('save').onclick=()=>{base=day;display()};
function download(name,body){
  const link=document.createElement('a');
  link.href=URL.createObjectURL(new Blob([body],{type:'text/csv'}));link.download=name;link.click();setTimeout(()=>URL.revokeObjectURL(link.href),2000);
}
$('csv').onclick=()=>{
  const lines=[];
  for(const [label,d] of [['baseline',base],['current',day]]){
    for(const row of d.rows){
      const rec={scenario:label,...row,...d.p,dayGallons:d.gallons,dayPurchasedKWh:d.bought,dayCostUSD:d.cost};
      if(!lines.length)lines.push(Object.keys(rec).join(','));
      lines.push(Object.values(rec).map(x=>typeof x==='number'?+x.toFixed(8):x).join(','));
    }
  }
  download('energy-day.csv',lines.join('\n'));
};
function bench(){
  const gain=n('tracked')-n('fixed')-n('controls');
  $('gain').textContent=$('solar').querySelector(':invalid')?'Check panel readings.':'Net change '+gain.toFixed(5)+' Wh. '+(Math.abs(gain)<1e-10?'Break-even.':gain>0?'Tracking wins this trial.':'Fixed wins this trial.');
  $('result').textContent=$('route').querySelector(':invalid')?'Check distances and energy.':'Separate '+(1000*n('wa')/n('a')).toFixed(3)+' vs loop '+(1000*n('wb')/n('b')).toFixed(3)+' mWh/m. Loop savings '+((n('wa')-n('wb'))*1000).toFixed(3)+' mWh per itinerary.';
}
$('solar').oninput=$('route').oninput=bench;
function integrate(){
  try{
    const raw=$('trace').value.trim().split(/\r?\n/);
    if(/^seconds,volts,amps$/i.test(raw[0].trim()))raw.shift();
    if(raw.length<2)throw Error('Supply at least two readings.');
    let wh=0,previous;
    const rows=raw.map((line,i)=>{
      const cells=line.split(',');
      if(cells.length!==3||cells.some(c=>!c.trim()||!Number.isFinite(+c)||+c<0))throw Error('Check numeric row '+(i+1)+'.');
      const [t,v,a]=cells.map(Number),power=v*a;
      if(previous){
        if(t<=previous.t)throw Error('Time must increase at row '+(i+1)+'.');
        wh+=(t-previous.t)*(power+previous.power)/7200;
      }
      if(!Number.isFinite(power+wh))throw Error('Reading out of range.');
      previous={t,power};return [t,v,a,power,wh].join(',');
    });
    $('energy').textContent=wh.toFixed(7)+' Wh · '+rows.length+' readings';
    return ['seconds,volts,amps,watts,cumulative_Wh',...rows].join('\n');
  }catch(e){$('energy').textContent=e.message;}
}
$('file').onchange=async e=>{const file=e.target.files[0];if(file){$('trace').value=await file.text();integrate()}};
$('trace').oninput=()=>{$('energy').textContent='Recalculate after edits.'};
$('integrate').onclick=integrate;
$('record').onclick=()=>{const csv=integrate();if(csv)download('meter-trial.csv',csv)};
display();bench();integrate();
