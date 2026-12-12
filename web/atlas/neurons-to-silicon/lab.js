'use strict'
const get=id=>document.getElementById(id)
const rows=[[0,0],[0,1],[1,0],[1,1]], labels=['switches','or','xor','network','evidence','record']
const titles=['Can you find the lamp’s rule?','Can one neuron learn OR?','Change just one word. What breaks?','Give the circuit a second question.']
const tasks=[
 'Close A. Leave it closed and close B. Now open A. Try all four combinations. When does the lamp go dark?',
 'The lamp should light when at least one switch is closed. Press Step one row. What changes when the lamp is wrong?',
 'The lamp should light when exactly one switch is closed. Try 10 passes twice. Can more practice fix the missed rows?',
 'Close both switches. The upper neuron asks “Any closed?” The lower asks “Both closed?” Watch the second answer cancel the first.']
const guides=[
 '<h3>From contacts to a nerve cell</h3><p>Each switch is a single-pole, single-throw contact (SPST). Open sends 0 and closed sends 1 in this simulation. The first lamp follows a fixed OR rule. Testing it does not change the circuit.</p><svg id="synapse" viewBox="0 0 540 188" role="img" aria-label="Two input branches converge on a cell body, with an outgoing axon. Toggle to compare with weights, a threshold and an output."><g fill="none" stroke-width="4" stroke-linecap="round"><g class="cell" stroke="#90d7c5"><path d="M64 39L106 56L143 46L207 87L270 95L214 106L153 146L106 131L63 145M106 56L85 82L58 78M143 46L136 22M106 131L74 107M153 146L135 166M270 95L332 85L398 100L455 91L489 71M455 91L486 117"/><ellipse cx="270" cy="95" rx="34" ry="26" fill="#65b99e"/><circle cx="270" cy="95" r="12" fill="#13484c"/><path class="pulse" stroke="#ffca68" d="M64 39L106 56L143 46L207 87L238 90M63 145L106 131L153 146L214 106L238 103M303 90L332 85L398 100L455 91L489 71"/><text x="118" y="100">Dendrites</text><text x="270" y="149">Cell body</text><text x="416" y="65">Axon</text></g><g class="model" stroke="#f5c075"><path class="pulse" d="M64 39H142L241 89M64 145H142L241 101M299 95H481"/><circle cx="270" cy="95" r="30" fill="#116055"/><text x="270" y="101">≥ 0</text><text x="109" y="27">Weight A</text><text x="109" y="173">Weight B</text><text x="270" y="149">Sum + bias</text><text x="416" y="73">Output</text></g></g></svg><button id="abstract" aria-pressed="false">Show the mathematical model</button><p id="analogy">Follow the two branches toward the cell body and the axon leading away. This sketch shows the direction of information flow.</p><p>A nerve cell receives many signals through its branches. We keep just two inputs and replace each connection with an adjustable number called a weight. The neuron adds the weighted signals and a starting offset, the bias. We leave out chemistry and timing. Next you will teach this model to reproduce the lamp.</p>',
 '<h3>Read the first correction</h3><p>Reset, then step once. All three numbers start at zero. Our lamp turns on at zero or above, so it starts on even with both switches open. The target is 0 and the lamp is 1. The error is 0 − 1 = −1. Neither switch supplied a signal. Only the bias changes, from 0 to −1. Now the lamp is off.</p><p>Each closed switch contributes its weight. Add the bias to get the score. For every row, subtract the lamp from the target. Add this error to the bias and to the weight of each closed switch. An open switch contributes zero, so its weight stays put.</p><p class="math">score = A × wA + B × wB + bias<br>error = target − lamp<br>new wA = wA + error × A<br>new wB = wB + error × B<br>new bias = bias + error</p><p>A pass visits 00, 01, 10, 11. Every correction can affect other rows. The table always retests all four with the current numbers.</p>',
 '<h3>Why even a billion passes would fail</h3><p>Imagine the bias is −1 so the lamp stays dark with both switches open. To light the lamp alone, A must add at least 1. B alone must also add at least 1. Close both and the result is at least 1 + 1 − 1 = 1. The lamp stays on. XOR needs it off.</p><p>Any negative bias creates the same conflict. Each input must overcome the entire deficit on its own. Adding both can only push the score higher. A nonnegative bias already fails at 00. That covers every possibility for this single threshold unit.</p><p>The repeating errors are a clue. The argument above is the proof. A GPU could try more weights per second and still face the same contradiction.</p>',
 '<h3>Three questions, three neurons</h3><p>Each neuron lights at a score of zero or higher. These weights were set by design. This stage demonstrates what the architecture can express. It does not train a multilayer network.</p><ol><li>ANY adds A + B − 1. Either switch is enough.</li><li>BOTH adds A + B − 2. It needs both switches.</li><li>OUT adds ANY − BOTH − 1. The second neuron cancels the first when both are active.</li></ol><p>The two middle signals are a hidden layer. They let the last neuron distinguish one closed switch from two. No extra information came from the switches.</p>'
]
const fresh=()=>({w:[0,0,0],n:0,log:[]})
const models=[null,fresh(),fresh()]
let page=0,row=0,timer=null,active=false
const tried=new Set(),tested=new Set(),trials=new Set()
const target=(i,r)=>i>=2?Number(r===1||r===2):Number(r!==0)
const score=(w,r)=>w[0]*rows[r][0]+w[1]*rows[r][1]+w[2]
const fire=n=>Number(n>=0)
function network(r){
 const [x,y]=rows[r],any=fire(x+y-1),both=fire(x+y-2)
 return [any,both,fire(any-both-1)]
}
function answer(i,r){
 if(i===0)return Number(rows[r][0]||rows[r][1])
 return i===3?network(r)[2]:fire(score(models[i].w,r))
}
const hits=i=>rows.filter((_,r)=>target(i,r)===answer(i,r)).length
const pair=r=>rows[r].join('')
const val=n=>n<0?'('+n+')':String(n)
const equation=(w,r)=>rows[r][0]+' × '+val(w[0])+' + '+rows[r][1]+' × '+val(w[1])+' + '+val(w[2])+' = '+score(w,r)
function circuit(){
 const [x,y]=rows[row],out=answer(page,row),[any,both]=network(row)
 const wire=(d,on)=>'<path class="wire '+(on?'hot':'')+'" d="'+d+'"/>'
 const label=(x,y,t)=>'<text x="'+x+'" y="'+y+'">'+t+'</text>'
 const node=(x,y,t,on)=>'<circle cx="'+x+'" cy="'+y+'" r="36" fill="'+(on?'#166554':'#19373f')+'" stroke="'+(on?'#fbc261':'#90b6b4')+'" stroke-width="3"/>'+label(x,y-2,t)+label(x,y+20,on)
 let view='',caption=''
 if(page===3){
  view=wire('M0 49H86 M32 49L90 162',x)+wire('M0 183H86 M32 183L90 70',y)+wire('M154 49L241 102',any)+wire('M154 183L241 130',both)+wire('M308 116H360',out)+node(120,49,'ANY',any)+node(120,183,'BOTH',both)+node(274,116,'OUT',out)+label(204,55,'+')+label(204,190,'−')
  caption='ANY '+any+' − BOTH '+both+' − 1 = '+(any-both-1)+'   ·   '+(out?'Light':'Dark')
 }else{
  view=wire('M0 49H106L155 91',x)+wire('M0 183H106L155 141',y)+wire('M216 116H360',out)+node(180,116,page?'SUM':'OR',page?score(models[page].w,row):out)
  if(page){
   const w=models[page].w
   view+=label(68,34,'wA = '+w[0])+label(68,211,'wB = '+w[1])+label(191,30,'Bias '+w[2])+wire('M180 40V79',w[2]!==0)+label(284,98,'≥ 0 ?')
   caption=equation(w,row)+'   ·   '+(out?'Zero or above':'Below zero')
  }else caption='A = '+x+'     ·     B = '+y+'     ·     Lamp = '+out
 }
 get('circuit').innerHTML=view
 get('circuit').setAttribute('aria-label',caption)
 get('signal').textContent=caption
 for(const [id,v] of [['A',x],['B',y]]){
  get(id).setAttribute('aria-pressed',String(!!v))
  get(id).querySelector('small').textContent=v?'Closed · 1':'Open · 0'
 }
 get('lamp').textContent=out?'ON · 1':'OFF · 0'
 get('led').classList.toggle('on',!!out)
 get('want').textContent=page?'Target '+target(page,row):'Output'
}
function render(message){
 const m=models[page],manual=page===0,multi=page===3
 circuit()
 get('mode').textContent=['FIXED CIRCUIT','ONE NEURON · OR','ONE NEURON · XOR','THREE NEURONS · XOR'][page]
 get('live').textContent=m?'Pass '+(Math.floor(m.n/4)+1)+' · Next '+pair(m.n%4):multi?'FIXED WEIGHTS':'TEST MODE'
 get('tableTitle').textContent=manual?'YOUR OBSERVATIONS':multi?'NETWORK TEST':'AFTER '+m.n+(m.n===1?' ROW':' ROWS')
 get('score').textContent=manual?tried.size+'/4 tried':hits(page)+'/4 correct'
 get('columns').innerHTML='<tr><th>A B</th>'+(multi?'<th>Any</th><th>Both</th>':'')+(manual?'':'<th>Target</th>')+'<th>Lamp</th>'+(manual?'':'<th>Check</th>')+'</tr>'
 get('cases').innerHTML=rows.map((_,r)=>{
  const t=target(page,r),l=answer(page,r),[a,b]=network(r)
  return '<tr class="'+(row===r?'selected':'')+'"><td><button data-row="'+r+'" aria-label="Test switches '+pair(r)+'">'+pair(r)+'</button></td>'+(multi?'<td>'+a+'</td><td>'+b+'</td>':'')+(manual?'':'<td>'+t+'</td>')+'<td>'+(manual&&!tried.has(r)?'—':l?'On':'Off')+'</td>'+(manual?'':'<td class="'+(t===l?'':'miss')+'">'+(t===l?'✓':'Miss')+'</td>')+'</tr>'
 }).join('')
 get('hint').textContent=m?'Select a row to inspect it without training. Step follows the “Next” indicator.':multi?'All four rows are computed. Select any row to trace it.':'Flip a switch or choose a row. 1 means closed or lit.'
 get('explain').innerHTML=message||(
 manual?(tried.size===4?'<b>You found OR.</b> Only 00 is dark. Now teach a neuron to copy this behavior, one example at a time.':'<b>Try it.</b> The first lamp already knows its rule. Test the missing rows, then teach a second lamp to do the same thing.'):
 multi?(row===3?'<b>Both fire.</b> ANY says yes, but BOTH also says yes. The second signal subtracts 1. The lamp goes dark, exactly as XOR requires.':row===0?'Neither middle neuron fires, so the lamp stays dark.':'Only ANY fires. There is no cancellation, so the lamp lights.'):
 '<b>Inspection only.</b> '+equation(m.w,row)+'. The weights are unchanged. Next training example is '+pair(m.n%4)+'.')
 get('play').textContent=timer?'Ⅱ Pause':multi?'▶ Trace all four':'▶ Slow run'
 if(m&&get('history').open)showLog()
}
function showLog(){
 const m=models[page]
 if(m)get('log').innerHTML=m.log.length?m.log.slice().reverse().map(s=>'<p>'+s+'</p>').join(''):'Step one row to begin.'
}
get('history').ontoggle=showLog
function stop(){clearInterval(timer);timer=null}
function inspect(r){
 stop();row=r
 if(page===0)tried.add(r)
 if(page===3)tested.add(r)
 render()
}
function train(count){
 const m=models[page],start=m.n,initial=m.w.join(', ')
 let last='',changed=0,e
 for(let i=0;i<count;i++){
  row=m.n%4
  const before=m.w,[x,y]=rows[row],t=target(page,row),l=answer(page,row);e=t-l
  m.w=[before[0]+e*x,before[1]+e*y,before[2]+e]
  m.n++;if(e)changed++
  last='<b>Row '+pair(row)+' · Before</b> '+equation(before,row)+'. Lamp '+l+', target '+t+'. Error = '+t+' − '+l+' = '+e+'.<br>'+
  (e?'<b>Correction</b> '+['wA','wB','bias'].map((k,j)=>k+' '+before[j]+' → '+m.w[j]).join(' &nbsp; · &nbsp; ')+'. ':'<b>Correct.</b> No change. ')+
  '<b>After</b> '+equation(m.w,row)+'. Lamp '+answer(page,row)+'.'
  m.log.push('<b>#'+m.n+'</b> '+last)
 }
 let msg=count===1?last:'<b>'+count+' examples · '+changed+' corrections.</b> Weights A, B and bias went from ['+initial+'] to ['+m.w.join(', ')+']. See each calculation in the training log.'
 if(count===1&&e&&start!==0)msg+='<p>'+(['A','B'].filter((_,j)=>rows[row][j]).join(' and ')||'Neither switch')+(row===0?' contributed a signal. Only the bias changed.':' supplied a signal. The active weights and bias each changed by '+e+'.')+'</p>'
 if(hits(page)===4)msg+='<p><b>All four agree.</b> Try the switches yourself. Another full pass will leave these weights alone.</p>'
 else if(page===2&&m.n>=4)msg+='<p>Some rows still disagree. Open “Why XOR fails” for the proof, then try the network.</p>'
 else if(start===0&&count===1&&page===1)msg+='<p>Only the bias changed. Fixing this row made other answers worse. The lamp now stays dark for every row. Step again to teach it what B does.</p>'
 render(msg)
}
function go(i){
 stop();page=i;row=0
 document.querySelectorAll('#tabs button').forEach((b,k)=>{if(k===i)b.setAttribute('aria-current','step');else b.removeAttribute('aria-current')})
 get('switches').hidden=i>3;get('biology').hidden=i!==4;get('record').hidden=i!==5
 if(i>=4){update();return}
 get('question').textContent=titles[i];get('instruction').textContent=tasks[i]
 get('next').textContent=['Teach the neuron →','Change the rule →','Build a network →','Return to biology →'][i]
 get('more').textContent=['Where is the neuron?','Explain the arithmetic','Why XOR fails','Show all three equations'][i]
 get('guide').hidden=true;get('guide').innerHTML=guides[i]
 if(i===0)get('abstract').onclick=()=>{
  const model=get('synapse').classList.toggle('abstract')
  get('abstract').setAttribute('aria-pressed',String(model))
  get('abstract').textContent=model?'Show the nerve cell':'Show the mathematical model'
  get('analogy').textContent=model?'The two weights describe how strongly the connections count. A single numerical threshold stands in for the decision to fire. This analogy leaves out much of what a cell does.':'Follow the branches toward the cell body, then the axon leading away.'
 }
 get('more').setAttribute('aria-expanded','false')
 get('controls').hidden=i===0
 for(const id of ['step','pass','ten','history'])get(id).hidden=!models[i]
 get('history').open=false
 if(i===0)tried.add(0)
 render(models[i]&&!models[i].n?'<b>Starting point.</b> Both weights and the bias are zero. Our neuron lights at zero or above. That is why all four lamps start on. Step once to correct row 00.':'')
}
get('A').onclick=()=>inspect(row^2)
get('B').onclick=()=>inspect(row^1)
get('cases').onclick=e=>{const b=e.target.closest('[data-row]');if(b){inspect(+b.dataset.row);get('cases').querySelector('[data-row="'+row+'"]').focus({preventScroll:true})}}
for(const [id,count] of [['step',1],['pass',4],['ten',40]])get(id).onclick=()=>{stop();train(count)}
get('reset').onclick=()=>{if(models[page])models[page]=fresh();else tested.clear();go(page)}
get('play').onclick=()=>{
 if(timer){stop();get('play').textContent=page===3?'▶ Trace all four':'▶ Slow run';return}
 let n=0
 function tick(){
  n++
  if(page===3){row=n-1;tested.add(row);if(n===4)stop();render()}
  else{if(n===12)stop();train(1);if(hits(page)===4){stop();get('play').textContent='▶ Slow run'}}
 }
 timer=setInterval(tick,2400);tick()
}
get('more').onclick=()=>{const g=get('guide');g.hidden=!g.hidden;get('more').setAttribute('aria-expanded',String(!g.hidden));if(!g.hidden)g.scrollIntoView({block:'nearest'})}
function route(){
 const name=location.hash.slice(1),i=labels.indexOf(name)
 go(i>=0?i:['reflection','ruler'].includes(name)?4:0)
 if(name==='reflection'||name==='ruler')get(name).scrollIntoView()
 else if(name)window.scrollTo(0,0)
}
function jump(i){history.pushState(null,'','#'+labels[i]);route()}
document.querySelectorAll('[data-page]').forEach(b=>b.onclick=()=>jump(+b.dataset.page))
get('next').onclick=()=>jump(page+1)
window.addEventListener('hashchange',route)
function update(){
 const cat=get('cat'),d=Number(get('diet').value),benefit=get('benefit').checked?2:0
 const effect=(benefit*100-4*(100-d))/100
 get('pct').textContent=d+'%'
 get('compare').textContent=cat.selectedOptions[0].text
 get('compare').style.width=(100*cat.value/548)+'%'
 get('ratio').textContent='Human / '+cat.selectedOptions[0].text.split(' ·')[0]+' = 548 / '+cat.value+' = '+(548/cat.value).toFixed(2)
 get('effect').textContent='Modeled effect = '+(effect>0?'+':'')+effect.toFixed(2)+'% ('+(effect>0?'beneficial':effect<0?'detrimental':'neutral')+')'
 const trial='Diet '+d+'%, benefit '+benefit+'% → '+get('effect').textContent
 const a=+get('long').value,b=+get('short').value,p=+get('predict').value
 const freq=a>0&&b>0?'Measured ratio = '+b+' / '+a+' = '+(b/a).toFixed(3)+(p>0?' · Difference from prediction '+(100*(b/a-p)/p).toFixed(1)+'%':''):'Enter two positive frequencies in Hz.'
 get('freq').textContent=freq
 get('summary').textContent=['Fixed OR · '+tried.size+'/4 cases tried','Training · outputs in order 00, 01, 10, 11',...[1,2].map(i=>{
 const m=models[i]
 return (i===1?'OR':'XOR')+' · '+(m.n?m.n+' examples · '+hits(i)+'/4 correct · [wA, wB, bias] = ['+m.w.join(', ')+'] · lamps '+rows.map((_,r)=>answer(i,r)).join(''):'untrained')
 }),'Fixed network · '+tested.size+'/4 cases traced manually or by playback',
 'Published turnover ratio · '+get('ratio').textContent,'GULO teaching model · current and saved comparisons',...new Set([...trials,trial]),'Ruler · predicted ratio '+(p>0?p:'unrecorded'),a>0&&b>0?freq:'No physical measurement recorded.'].join('\n')
 return trial
}
function saveTrial(){trials.add(update())}
get('diet').oninput=update
get('diet').onchange=get('benefit').onchange=saveTrial
get('cat').onchange=update
for(const id of ['long','short','predict'])get(id).oninput=update
saveTrial()
function record(){
 update()
 return ['ATLAS · From Neurons to Silicon and Back Again','https://randosy.github.io/project-atlas/atlas/neurons-to-silicon/',new Date().toISOString(),get('summary').textContent,...Array.from(document.querySelectorAll('#record textarea'),t=>t.parentElement.firstChild.textContent+'\n'+(t.value||'—'))].join('\n\n')
}
get('save').onclick=()=>{
 const link=document.createElement('a')
 link.href=URL.createObjectURL(new Blob([record()],{type:'text/plain'}))
 link.download='ATLAS-investigation.txt';link.click();setTimeout(()=>URL.revokeObjectURL(link.href),5000)
}
window.addEventListener('beforeprint',()=>get('paper').textContent=record())
get('print').onclick=()=>window.print()
route()
