<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>IAS | Beyond Step Count</title>
<style>
*{box-sizing:border-box}body{background:#eff4f7;color:#102b46;font:16px system-ui;margin:0 auto;max-width:1120px;padding:3vw}header,.line{display:flex;align-items:center;flex-wrap:wrap;gap:12px;justify-content:space-between}header{border-top:6px solid #1269ad;padding-top:14px}b{letter-spacing:1px}h1{margin:12px 0;font-size:clamp(25px,4vw,38px)}button,select{font:inherit;padding:8px 12px;border-radius:7px;border:1px solid #aac;background:white;color:inherit}button{cursor:pointer;background:#094c89;color:white;box-shadow:0 3px #062948}button:disabled{opacity:.45}.cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(155px,1fr));gap:12px;margin:15px 0}article,main{background:white;border-radius:10px;padding:16px}strong{display:block;font-size:1.6em}small,p{color:#486279}#plot{display:flex;align-items:end;height:215px;gap:4px;padding-top:14px;border-bottom:1px solid #346}.bar{flex:1;min-width:0;background:#1064b1;position:relative;border:0;border-radius:3px 3px 0 0;padding:0;box-shadow:none}.bar:hover,.bar:focus{background:#ee9e2f}.gap{background:repeating-linear-gradient(45deg,#ccd5de,#ccd5de 3px,#fff 3px,#fff 6px)}.bar span{position:absolute;top:100%;left:0;color:#345;font-size:12px}#detail{margin-top:32px;font-weight:bold;min-height:2em}table{border-collapse:collapse;width:100%}td,th{padding:6px;text-align:right;border-bottom:1px solid #ddd}summary{cursor:pointer} @media(max-width:620px){.bar:nth-child(even) span{display:none}body{font-size:14px}#plot{gap:2px}}
</style>
<header><b>IAS &nbsp; / &nbsp; @TITLE@</b><small>Indianapolis local time · Offline report</small></header>
<div class="line"><h1>Beyond Step Count</h1><div><button id="prev" aria-label="Earlier date">‹</button> <select id="pick" aria-label="Day"></select> <button id="next" aria-label="Later date">›</button></div></div>
<div class="cards" id="cards"></div>
<main><div class="line"><b>Steps by hour</b><small id="scale"></small></div><div id="plot"></div><div id="detail" aria-live="polite"></div>
<small>Striped = missing steps. Thin blue line = reported zero. Choose a bar for details.</small>
<details><summary>Hourly readings</summary><table><thead><tr><th>Time & offset</th><th>Steps</th><th>Meters</th><th>Mean bpm</th></tr></thead><tbody id="data"></tbody></table></details></main>
<p>Totals cover reported hours only. Mean bpm weights each reported hour equally. It includes rest and cannot establish effort during walking. Missing hours may reflect nonwear, inactivity or incomplete sync.</p>
<script>
const days=@DAILY@,hours=@HOURLY@,el=id=>document.getElementById(id),sel=el('pick'),fmt=x=>x==null?'—':x.toLocaleString('en-US',{maximumFractionDigits:1});
days.forEach(d=>sel.add(new Option(d.day,d.day)));sel.selectedIndex=days.length-1;
function draw(){
const d=days[sel.selectedIndex],r=hours.filter(h=>h.day===d.day),mx=Math.max(1,...r.map(x=>x.steps||0));
el('prev').disabled=!sel.selectedIndex;el('next').disabled=sel.selectedIndex===days.length-1;
el('cards').innerHTML=[['Steps',d.steps,d.step_hours],['Meters',d.meters,d.distance_hours],['Mean bpm',d.mean_of_hourly_bpm,d.hr_hours]].map(([k,v,n])=>'<article>'+k+'<strong>'+fmt(v)+'</strong><small>'+n+' / '+d.hours+' hours reported</small></article>').join('');
el('plot').replaceChildren();el('scale').textContent='Daily scale 0 – '+fmt(mx);el('detail').textContent='Select an hour to compare steps and heart rate.';el('data').replaceChildren();
for(const h of r){
const label=h.local.slice(11,16)+' '+h.local.slice(19),info=label+'  ·  '+fmt(h.steps)+' steps  ·  '+fmt(h.meters)+' m  ·  '+fmt(h.bpm)+' bpm';
let b=document.createElement('button');b.className='bar'+(h.steps==null?' gap':'');b.title=info;b.setAttribute('aria-label',info);b.style.height=h.steps==null?'100%':Math.max(1,h.steps/mx*100)+'%';b.innerHTML='<span>'+label.slice(0,2)+'</span>';b.onclick=b.onfocus=b.onmouseenter=()=>el('detail').textContent=info;el('plot').append(b);
let tr=el('data').insertRow();[label,fmt(h.steps),fmt(h.meters),fmt(h.bpm)].forEach(x=>tr.insertCell().textContent=x);
}}
sel.onchange=draw;el('prev').onclick=()=>{sel.selectedIndex--;draw()};el('next').onclick=()=>{sel.selectedIndex++;draw()};draw();
</script></html>
