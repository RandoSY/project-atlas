'use strict';
const $=id=>document.getElementById(id), U='6e400001-b5a3-f393-e0a9-e50e24dcca9e', B='a71a5001-c006-4210-a00a-000000000001', R='48c5d828-ac2a-442d-97a3-0c9822b04979';
const choice=()=>$('model').value;
const descriptions={rt0:'Factory BLE · motion, pen, light, acceleration, battery and estimated pose.',alvik:'ATLAS MicroPython bridge · timed drive and stop. Demand selects a percentage of wheel speed.',xrp:'ATLAS MicroPython bridge · timed drive and stop. Demand selects motor effort.',cutebot:'ATLAS Arduino / NimBLE bridge · timestamped ultrasonic wall range and timed drive. Demand selects motor power.'};
const lessons={wall:'Wall approach · ultrasonic speed',silverfish:'Silverfish · light avoidance',acceleration:'Acceleration sampling',square:'Pen square',survey:'Sensor survey',benchmark:'Three timed trials'};
let device,writer,worker,waiting,rows=[],queue=Promise.resolve(),busy=false,closing=false,peerOK=false,loadId=0;
const hex=buf=>Array.from(buf,b=>b.toString(16).padStart(2,'0')).join('');
const bytes=s=>Uint8Array.from(s.match(/../g)||[],x=>parseInt(x,16));
const say=s=>$('status').textContent=s;
function controls(){const connected=!!writer;$('model').disabled=!!device||busy;$('connect').disabled=busy||closing;$('connect').textContent=connected?'Disconnect':'Connect robot';$('live').disabled=!connected||busy||closing;$('demo').disabled=busy||closing;$('load').disabled=busy;$('lesson').disabled=busy}
function publishFile(name,content){const a=document.createElement('a');a.href=URL.createObjectURL(new Blob([content]));a.download=name;a.click();setTimeout(()=>URL.revokeObjectURL(a.href),1000)}
function rejectWait(error){if(waiting){waiting.reject(Error(error));waiting=null}}
function crc(data){let n=0;for(const b of data){n^=b;for(let i=0;i<8;i++)n=((n<<1)^((n&128)?7:0))&255}return n}
function notify(e){const v=e.target.value,b=new Uint8Array(v.buffer,v.byteOffset,v.byteLength),h=hex(b);
 if(choice()==='rt0'){if(b.length!==20||crc(b.slice(0,19))!==b[19])return;if(['0004','011d'].includes(h.slice(0,4))){finish('Robot stop or motor stall');return}}
 if(waiting&&h.startsWith(waiting.prefix)){waiting.resolve(h);waiting=null}}
function write(b){const dest=writer;const task=queue.then(()=>{if(!dest||dest!==writer)throw Error('Robot disconnected');return dest.properties.write?dest.writeValueWithResponse(b):dest.writeValueWithoutResponse(b)});queue=task.catch(()=>{});return task}
async function transaction(m){let timer;const promise=m.prefix==='-'?null:new Promise((resolve,reject)=>{waiting={resolve,reject,prefix:m.prefix};timer=setTimeout(()=>rejectWait('Robot response timeout'),m.timeout*1000)});promise?.catch(()=>{});try{await write(bytes(m.data));const result=promise?await promise:'';if(choice()!=='rt0'&&m.data==='490a'&&new TextDecoder().decode(bytes(result)).trim()===choice())peerOK=true;return result}finally{clearTimeout(timer);waiting=null}}
async function finish(message){if(closing)return;closing=true;const active=worker;worker=null;active?.terminate();rejectWait(message);controls();
 try{if(busy&&writer&&active?.live&&peerOK){if(choice()==='rt0'){const b=new Uint8Array(20);b.set([0,3,255]);b[19]=crc(b.slice(0,19));await write(b)}else await write(new TextEncoder().encode('S\n'))}}
 catch(e){message+=' · '+e.message}finally{busy=false;closing=false;say(message);controls()}}
async function connect(){if(device?.gatt.connected){device.gatt.disconnect();return}if(!navigator.bluetooth)throw Error('Open this page in Chrome or Edge with Bluetooth enabled.');
 const model=choice(),root=model==='rt0',svc=root?U:B;
 const filters=[{services:[root?R:B]}];
 device=await navigator.bluetooth.requestDevice({filters,optionalServices:[svc]});controls();const d=device;
 d.addEventListener('gattserverdisconnected',()=>{if(d!==device)return;writer=null;device=null;peerOK=false;finish('Disconnected');controls()},{once:true});
 try{const server=await d.gatt.connect(),service=await server.getPrimaryService(svc);
 const sendId=svc.replace(root?'0001-':'5001-',root?'0002-':'5002-'),readId=svc.replace(root?'0001-':'5001-',root?'0003-':'5003-');
 const rx=await service.getCharacteristic(readId),tx=await service.getCharacteristic(sendId);rx.addEventListener('characteristicvaluechanged',notify);await rx.startNotifications();writer=tx;peerOK=root;say('Connected · '+(d.name||model))}
 catch(e){d.gatt.disconnect();device=null;writer=null;throw e}finally{controls()}}
async function loadLesson(){const id=++loadId;const r=await fetch('python/examples/'+$('lesson').value+'.py');if(!r.ok)throw Error('Lesson download failed');const code=await r.text();if(id===loadId)$('code').value=code}
function selectModel(){const id=choice();$('cap').textContent=descriptions[id];$('lesson').replaceChildren();for(const [key,name] of Object.entries(lessons)){if((key==='wall' && id==='cutebot')||(id==='rt0' && key!=='wall')||key==='benchmark')$('lesson').add(new Option(name,key))}return loadLesson()}
function start(live){if(busy||closing)return;if(live&&!writer)throw Error('Connect a robot first');const code=$('code').value;if(!code.trim())throw Error('Load a lesson first.');const w=new Worker('python-worker.js');worker=w;w.live=live;busy=true;rows=[];$('out').textContent='';controls();say('Starting Python · '+(live?'physical robot':'example data'));
 w.onerror=e=>finish(e.message);w.onmessage=async({data:m})=>{if(worker!==w)return;if(m.type==='row'){rows.push(m.row);$('out').textContent=rows.slice(-16).map(r=>JSON.stringify(r)).join('\n');return}
 if(m.type==='exchange'){try{if(!live)throw Error('Example run cannot write Bluetooth');const result=await transaction(m);if(worker===w)w.postMessage({type:'reply',id:m.id,hex:result})}catch(e){if(worker===w)w.postMessage({type:'reply',id:m.id,error:e.message})}return}
 finish(m.type==='done'?'Completed · '+rows.length+' records':m.message)};
 w.postMessage({type:'run',code,model:choice(),live})}
function bind(id,action){$(id).onclick=async()=>{try{await action()}catch(e){say(e.message);controls()}}}
bind('connect',connect);bind('demo',()=>start(false));bind('live',()=>start(true));bind('stop',()=>finish('Stopped'));bind('load',loadLesson);bind('save',()=>publishFile('atlas-lesson.py',$('code').value));
bind('csv',()=>{if(!rows.length)throw Error('Run a lesson that logs measurements first');const cols=[...new Set(rows.flatMap(Object.keys))],q=v=>'"'+String(v??'').replaceAll('"','""')+'"';publishFile('atlas-trial.csv',[cols,...rows.map(r=>cols.map(k=>r[k]))].map(r=>r.map(q).join(',')).join('\r\n'))});
$('file').onchange=async()=>{const f=$('file').files[0];if(f){++loadId;$('code').value=await f.text()}};
$('model').onchange=()=>selectModel().catch(e=>say(e.message));const requestedModel=new URLSearchParams(location.search).get('model');
if(Object.hasOwn(descriptions,requestedModel))$('model').value=requestedModel;
selectModel().catch(e=>say(e.message));controls();

bind('rangeCSV',()=>{
 const valid=rows.filter(r=>Number.isFinite(r.time_ms)&&Number.isFinite(r.range_mm));
 if(valid.length<2)throw Error('Run a wall-approach lesson with at least two valid ranges first.');
 publishFile('wall-range-'+valid[0].source+'.csv',['time_s,range_cm',...valid.map(r=>(r.time_ms/1000)+','+(r.range_mm/10))].join('\r\n'))
});
