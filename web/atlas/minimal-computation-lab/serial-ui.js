/* Virtual COM terminal decodes actual GPIO transitions, not the score register. */
(()=>{
 let rx=new AtlasSerialReceiver();let lastCPU=null,index=0,history=[],rawHistory='',prevRaw='';
 const term=document.createElement('section');term.style.cssText='border:1px solid #91a5b5;border-radius:5px;background:#eff5f8;padding:6px;margin:3px 0;flex:none';
 term.innerHTML='<div class="row"><b id="serialTitle">COM-SIM · 9600 / 8N1</b><label><input type="checkbox" id="serialEnable"> Decode selected UART</label><button id="serialClear">Clear</button><button id="serialSave">Save log</button></div><pre id="serialLog" style="background:#122b25;color:#b9ffcb;min-height:64px;max-height:120px;overflow:auto;padding:8px;white-space:pre-wrap;margin:6px 0;font:12px/1.4 monospace">Waiting for a transmitted result…</pre><details><summary>Received ASCII / protocol</summary><pre id="serialRaw" style="white-space:pre-wrap;max-height:100px;overflow:auto"></pre><small>ASCII R,state,mmmm CR LF. 3 = hit; 4 = false start (no valid time); 5 = timeout. Reaction firmware uses dedicated GP1 TX; other BASIC programs default to GP0. Browser terminal, not an OS COM port.</small></details>';
 const output=term.querySelector('#serialLog'),raw=term.querySelector('#serialRaw');
 function refresh(){output.textContent=rawHistory||'Waiting for serial data…';raw.textContent=history.map(m=>m.raw).join('');output.scrollTop=output.scrollHeight;}
 function show(){
  if(!cpu)return;
  const pin=AtlasLiveProgram.serialPin($('source').value,builtBasic,boardProfile);term.querySelector('#serialTitle').textContent='COM-SIM · 9600 / 8N1 · inverted GP'+pin;
  if(lastCPU!==cpu||rx.pin!==pin){rx=new AtlasSerialReceiver(pin);index=0;lastCPU=cpu;prevRaw='';rawHistory='';history=[];refresh();}
  if(boardProfile||term.querySelector('#serialEnable').checked||$('source').value.includes('__ATLAS_TX:')){rx.scan(cpu.trace,cpu.cycles);if(rx.messages.length>index){history.push(...rx.messages.slice(index));index=rx.messages.length;refresh();}if(rx.raw!==prevRaw){rawHistory=rx.raw;prevRaw=rx.raw;refresh();}}
  const animation=$('animation')&&!$('animation').hidden&&$('avSerialHost'),game=!$('game').hidden,program=!$('program').hidden,bench=!$('bench').hidden,workbench=!$('workbench').hidden&&$('pwRunStage')&&!$('pwRunStage').hidden;
  if(!game&&!program&&!bench&&!workbench&&!animation){term.hidden=true;return;}term.hidden=false;
  const host=animation?$('avSerialHost'):workbench?$('pwSerialHost'):game?$('virtualComHost'):program?$('program').querySelectorAll('.panel')[2]:$('bench').querySelectorAll('.panel')[1];
  if(term.parentNode!==host)host.append(term);
 }
 term.querySelector('#serialClear').onclick=()=>{history=[];rawHistory='';rx.raw='';rx.pending='';prevRaw='';refresh();};
 term.querySelector('#serialSave').onclick=()=>download('atlas-serial-log.txt',rawHistory,'text/plain');
 const oldRender=render;render=function(){oldRender();show();};
 const oldGame=gameView;gameView=function(){oldGame();show();};
 window.atlasSerialRefresh=show;show();
})();
