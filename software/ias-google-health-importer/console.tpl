<!doctype html><html lang=en><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1"><title>IAS · Google Health</title>
<style>body{font:16px system-ui;color:#123454;background:#eef4f7;max-width:1050px;margin:3vh auto;padding:12px}header{border-top:6px solid #07589e;padding:12px 0;font-weight:bold}section,pre{background:white;padding:16px;border-radius:10px;margin:12px 0}button,input,select{font:inherit;padding:7px;border:1px solid #abc;border-radius:6px;margin:5px 2px;max-width:100%}button{background:#115396;color:white;box-shadow:0 3px #082d59;cursor:pointer}button:hover,button.active{background:#007568}button:disabled{opacity:.5}pre{max-height:36vh;overflow:auto;white-space:pre-wrap;overflow-wrap:anywhere;font-size:14px}#status{font-weight:bold;color:#814012}h2{margin:0}small{display:block;margin:8px 0}</style>
<header>PROJECT ATLAS &nbsp; / &nbsp; IAS &nbsp; · &nbsp; Beyond Step Count &nbsp; | &nbsp; Private local session</header>
<nav><button>1 · Log in</button><button>2 · Search Google</button><button>3 · Archive & compare</button></nav>
<div id=dates>From <input type=date id=first> through <input type=date id=last> <small>Inclusive dates · Indianapolis time for timestamped readings</small></div>
<section><h2>Connect your Fitbit account</h2><p>Save the Desktop OAuth file as <b>IAS-Health/client.json</b> in your home folder. Activity and health measurements are requested read-only. Select any additional categories before login.</p>
<div id=extra></div><button id=login>Log in with Google</button><span id=auth></span><small>Use the same account every time. For SSH, follow the authorization link in your terminal.</small></section>
<section hidden><select id=metric></select><select id=family><option value=wear>Google wearables only</option><option value=all>All sources</option></select><small id=hint></small>
<button id=check>Check sources on first date</button><button id=search>Search</button><button id=more disabled>Next page</button></section>
<section hidden><button id=archive>Import wearable hours</button><button id=local>Read archive</button><button id=dashboard>Open dashboard</button>
<p>Compare with an equal span starting <input id=other type=date><button id=compare>Compare</button></p>
<small>Import both periods first. Mean bpm during hours containing steps includes rest. Check paired hours before drawing conclusions about effort.</small></section>
<div id=status role=status></div><input id=find placeholder="Filter displayed records"><button id=save disabled>Save filtered JSON</button><pre id=out>Ready.</pre>
<script>
const $=id=>document.getElementById(id),key=location.hash.slice(1),tabs=[...document.querySelectorAll('nav button')];let info,rows=[],meta={},busy=false;
function tab(i){document.querySelectorAll('section').forEach((s,j)=>s.hidden=i!==j);tabs.forEach((b,j)=>b.classList.toggle('active',i===j));$('dates').hidden=i===0}
tabs.forEach((b,i)=>b.onclick=()=>tab(i));tab(0);
for(let x of ['sleep','nutrition','mindfulness','ecg','irn'])$('extra').insertAdjacentHTML('beforeend','<label><input type=checkbox value="'+x+'">'+x+' </label>');
function visible(){return rows.filter(r=>JSON.stringify(r).toLowerCase().includes($('find').value.toLowerCase()))}
function render(){let v=visible();$('save').disabled=!v.length;$('out').textContent=v.length?JSON.stringify(v,null,2):'No matching records on this page.'}
$('find').oninput=render;
$('save').onclick=()=>{let a=document.createElement('a');a.href=URL.createObjectURL(new Blob([JSON.stringify({query:meta,records:visible()},null,2)],{type:'application/json'}));a.download='IAS-selection.json';a.click();setTimeout(()=>URL.revokeObjectURL(a.href),5000)};
function hint(){let n=$('metric').value,[kind,scope,version]=info.metrics[n],no=n==='sleep'||kind==='Food';$('family').disabled=no;if(no)$('family').value='all';$('hint').textContent=scope+' · '+version+' · '+(kind==='Food'?'Catalog ignores dates':n==='electrocardiogram'?'From date onward, no upper bound':n==='sleep'?'Wake date, all sources': ['total-calories','calories-in-heart-rate-zone','floors'].includes(n)?'Hourly aggregates':'Reported records');$('more').disabled=true}
$('metric').onchange=hint;for(let id of ['family','first','last'])$(id).onchange=()=>$('more').disabled=true;
async function run(op){
if(busy)return;busy=true;let win=op==='dashboard'?window.open('about:blank','_blank'):null;
let q={op,metric:$('metric').value,wear:$('family').value==='wear',first:$('first').value,last:$('last').value,other:$('other').value,extras:[...document.querySelectorAll(':checked')].filter(x=>x.type==='checkbox').map(x=>x.value)};
$('status').textContent=op==='login'?'Complete Google consent in the browser or follow the terminal link.':'Working…';
if(op!=='next'){meta=q;$('more').disabled=true}
try{
let r=await fetch('/api',{method:'POST',headers:{'X-IAS':key,'Content-Type':'application/json'},body:JSON.stringify(q)});
if(!r.ok)throw Error('Use the full private link from the terminal.');let d=await r.json();if(d.error)throw Error(d.error);
if(op==='info'){info=d;for(let n in d.metrics)$('metric').add(new Option(n,n));$('metric').value='steps';$('first').value=$('last').value=d.yesterday;let dt=new Date(d.yesterday+'T12:00:00Z');dt.setUTCMonth(dt.getUTCMonth()-6);$('other').value=dt.toISOString().slice(0,10);hint();$('auth').textContent=d.logged?' Saved authorization found.':' Login needed.';if(d.logged)tab(1);$('status').textContent='';return}
if(d.html){if(!win)throw Error('Allow local popups or open dashboard.html from disk.');win.document.write(d.html);win.document.close();$('status').textContent='Dashboard opened';return}
if(op==='login'){$('auth').textContent=' Authorized';tab(1)}
if(d.done){$('more').disabled=true;$('status').textContent='End of results. Last page retained.';return}
rows=d.rows||d.local||d.comparison||[];$('find').value='';render();if(d.message)$('out').textContent=d.message;
$('status').textContent=d.message?'Operation finished':rows.length+' records on this page · '+(d.rows?meta.metric+' · '+(meta.wear?'wearables':'all sources')+' · Next page checks for more':op);
$('more').disabled=!d.rows;
}catch(e){if(win)win.close();$('status').textContent=e.message;rows=[];$('save').disabled=true;$('out').textContent='';$('more').disabled=true}
finally{busy=false}}
for(let x of ['login','check','search','archive','local','compare','dashboard'])$(x).onclick=()=>run(x);
$('more').onclick=()=>run('next');run('info');
</script></html>
