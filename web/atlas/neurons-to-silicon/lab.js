const get=id=>document.getElementById(id)
const rows=[[0,0],[0,1],[1,0],[1,1]], trained={}, trials=new Set()
let a,b,bias,passes
const target=(x,y)=>get('rule').value==='OR'?x|y:x^y
const lamp=(x,y)=>Number(a*x+b*y+bias>=0)
function show(){
 let hits=0
 get('cases').innerHTML=rows.map(([x,y])=>{
  const t=target(x,y),l=lamp(x,y),ok=t===l
  hits+=Number(ok)
  return '<tr class="'+(ok?'':'miss')+'">'+[x,y,t,l,ok?'Yes':'Miss'].map(v=>'<td>'+v+'</td>').join('')+'</tr>'
 }).join('')
 get('score').textContent=passes+' passes · '+hits+'/4 correct'
 get('weights').textContent='Weights A, B = '+a+', '+b+' · Bias = '+bias
 if(passes)trained[get('rule').value]=get('score').textContent+' · '+get('weights').textContent+' · Lamps (00,01,10,11) '+rows.map(r=>lamp(...r)).join('')
 update()
}
function train(n){
 for(let i=0;i<n;i++){
  for(const [x,y] of rows){
   const e=target(x,y)-lamp(x,y)
   a+=e*x;b+=e*y;bias+=e
  }
  passes++
 }
 show()
}
function reset(){a=b=bias=passes=0;show()}
function update(){
 const cat=get('cat'),d=Number(get('diet').value),benefit=get('benefit').checked?2:0
 const effect=(benefit*100-4*(100-d))/100
 get('pct').textContent=d+'%'
 get('ratio').textContent='Human / '+cat.selectedOptions[0].text.split(' ·')[0]+' = 548 / '+cat.value+' = '+(548/cat.value).toFixed(2)
 get('effect').textContent='Modeled effect = '+(effect>0?'+':'')+effect.toFixed(2)+'% ('+(effect>0?'beneficial':effect<0?'detrimental':'neutral')+')'
 trials.add('Diet '+d+'%, benefit '+benefit+'% → '+get('effect').textContent)
 get('summary').textContent=['Latest trained results',...['OR','XOR'].map(k=>k+' · '+(trained[k]||'untried')),'','Published turnover ratio · '+get('ratio').textContent,'','GULO toy model · current settings and comparisons',...trials].join('\n')
}
function record(){
 return ['ATLAS · From Neurons to Silicon and Back Again','https://randosy.github.io/project-atlas/atlas/neurons-to-silicon/',new Date().toISOString(),get('summary').textContent,...Array.from(document.querySelectorAll('#record textarea'),t=>t.parentElement.firstChild.textContent+'\n'+(t.value||'—'))].join('\n\n')
}
get('save').onclick=()=>{
 const link=document.createElement('a')
 link.href=URL.createObjectURL(new Blob([record()],{type:'text/plain'}))
 link.download='ATLAS-investigation.txt';link.click();setTimeout(()=>URL.revokeObjectURL(link.href),5000)
}
window.addEventListener('beforeprint',()=>get('paper').textContent=record())
get('print').onclick=()=>window.print()
get('step').onclick=()=>train(1)
get('train').onclick=()=>train(10)
get('reset').onclick=get('rule').onchange=reset
get('diet').oninput=()=>{const old=new Set(trials);update();trials.clear();old.forEach(x=>trials.add(x))}
get('diet').onchange=get('benefit').onchange=get('cat').onchange=update
reset()
