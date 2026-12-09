const base = 'https://cdn.jsdelivr.net/pyodide/v0.27.7/full/';
let pending, serial = 0;
self.exchangePacket = (data, prefix, timeout) => new Promise((resolve,reject)=>{
  if (pending) {reject(Error('Await each robot call before starting another.'));return}
  const id=++serial; pending={resolve,reject,id};postMessage({type:'exchange',id,data,prefix,timeout});
});
self.logRow = text=>postMessage({type:'row',row:JSON.parse(text)});
onmessage=async({data:m})=>{
 if(m.type==='reply'){if(pending?.id===m.id){const p=pending;pending=null;m.error?p.reject(Error(m.error)):p.resolve(m.hex)}return}
 if(m.type!=='run')return;
 try{
  importScripts(base+'pyodide.js');
  const py=await loadPyodide({indexURL:base});
  const response=await fetch('python/atlas_robot.py'); if(!response.ok)throw Error('Cannot load Python adapter');
  py.FS.writeFile('atlas_robot.py',await response.text());
  py.globals.set('model',m.model);py.globals.set('live',m.live);py.globals.set('lesson_source',m.code);
  await py.runPythonAsync(`import sys, json, time
sys.path.insert(0, ".")
from js import exchangePacket, logRow
from atlas_robot import Robot, ExampleTransport
async def exchange(data, prefix, timeout):
    result = await exchangePacket(data.hex(), "-" if prefix is None else prefix.hex(), timeout)
    return bytes.fromhex(str(result))
async def log(row):
    logRow(json.dumps(dict(row, model=model, source="robot" if live else "example", host_ms=round((time.monotonic()-start)*1000))))
start=time.monotonic()
robot=Robot(model,exchange if live else ExampleTransport(model).exchange,log)
await robot.identify()
ns={}
exec(compile(lesson_source,"atlas_lesson.py","exec"),ns)
await ns["main"](robot)`);
  postMessage({type:'done'});
 }catch(e){postMessage({type:'error',message:String(e)})}
};
