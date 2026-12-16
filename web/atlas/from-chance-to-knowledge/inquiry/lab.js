"use strict";
const $=id=>document.getElementById(id), sum=a=>a.reduce((s,v)=>s+v,0),avg=a=>sum(a)/a.length;
const seq=(n,f)=>Array.from({length:n},(_,i)=>f(i)),fmt=x=>x.toFixed(2),pct=x=>fmt(100*x)+'%';
const sorted=a=>[...a].sort((x,y)=>x-y);
function quant(a,p){let x=(a.length-1)*p,i=Math.floor(x);return a[i]+(x-i)*((a[i+1]??a[i])-a[i])}
function rng(seed){return ()=>((seed=(Math.imul(1664525,seed)+1013904223)>>>0)/4294967296)}
function toss(n,p,r){let k=0;for(let i=0;i<n;i++)if(r()<p)k++;return k}
function fit(data,sq){
 let z=x=>sq?x*x:x,X=data.map(t=>z(t[0])),Y=data.map(t=>t[1]),mx=avg(X),my=avg(Y);
 let xx=sum(X.map(x=>(x-mx)**2)),xy=sum(X.map((x,i)=>(x-mx)*(Y[i]-my))),yy=sum(Y.map(y=>(y-my)**2));
 let b=xy/xx,a=my-b*mx;return {a,b,r:xy/Math.sqrt(xx*yy),predict:x=>a+b*z(x)}
}
function tails(p){
 let a=[(1-p)**100];for(let k=1;k<=100;k++)a.push(a[k-1]*(101-k)/k*p/(1-p));
 return seq(102,k=>[sum(a.slice(k)),sum(a.slice(0,k))])
}
const fair=tails(.5),biased=tails(.65);
function risks(p,c){return seq(102,k=>[k,fair[k][0],biased[k][1],(1-p)*fair[k][0]+p*c*biased[k][1]])}
const best=a=>a.reduce((x,y)=>x[3]<=y[3]?x:y);
const teal='#087369',red='#af421b';
function plot(x0,x1,y0,y1,label,draw){
 const X=x=>68+536*(x-x0)/(x1-x0),Y=y=>232-202*(y-y0)/(y1-y0);
 let s='<svg role="img" aria-label="'+label+'" viewBox="0 0 640 302">';
 const text=(x,y,t)=>'<text text-anchor="middle" x="'+x+'" y="'+y+'">'+t+'</text>';
 for(let i=0;i<=4;i++){
 let y=y0+(y1-y0)*i/4,x=x0+(x1-x0)*i/4;
 s+='<path stroke="#d2e0db" d="M68 '+Y(y)+'h536"/>'+text(32,Y(y)+5,+y.toFixed(3))+text(X(x),256,+x.toFixed(2))
 }
 return s+draw(X,Y)+text(335,289,label)+'</svg>'
}
function line(a,X,Y,c=teal,dash='none'){return '<polyline fill="none" stroke="'+c+'" stroke-width="3" stroke-dasharray="'+dash+'" points="'+a.map(([x,y])=>X(x)+','+Y(y)).join(' ')+'"/>'}
function hist(a,l,h,title,bins=24){
 if(h===l)h=l+1;
 let b=Array(bins).fill(0);for(let x of a)b[Math.min(bins-1,Math.floor((x-l)*bins/(h-l)))]++;
 return plot(l,h,0,Math.ceil(Math.max(...b)/4)*4,title,(X,Y)=>b.map((n,i)=>'<rect fill="'+teal+'" x="'+X(l+i*(h-l)/bins)+'" y="'+Y(n)+'" width="'+(536/bins-1)+'" height="'+(Y(0)-Y(n))+'"/>').join(''))
}

function markWave(scope,phases,duty){
 const g=scope.querySelector('.marks'),a=phases.slice(0,4);
 g.innerHTML=a.map((p,i)=>'<circle cx="'+(60+72*(i+p))+'" cy="'+(p<duty?42:96)+'" r="5" fill="#a5421c"/>').join('');
 scope.querySelector('.times').innerHTML='<b>FIRST FOUR LOOKS</b>'+a.map((p,i)=>Math.floor((i+p)*100)/10+' ms '+(p<duty?'ON':'OFF')).join(' · ')
}
function compute(i,j,r){
 if(i===0){
 let n=j?64:4,phases=seq(n,()=>j===2?.1:r()),a=[phases.filter(v=>v<.25).length/n,...seq(1999,()=>j===2?1:toss(n,.25,r)/n)],m=avg(a);
 markWave($('setup'),phases,.25);
 return ['First batch '+Math.round(a[0]*n)+' ON out of '+n+'. Average across 2,000 batches '+pct(m)+' · spread '+fmt(100*Math.sqrt(avg(a.map(x=>(x-m)**2))))+' percentage points. True fraction 25%.',hist(a,0,1,'Fraction HIGH  /  batches per bin',20),['batch','fraction'],a.map((x,k)=>[k+1,x])]
 }
 if(i===1){
 let a=$('values').value.trim().split(/[\s,;]+/).map(Number);
 if(a.length<3||a.length>200||a.some(x=>!Number.isFinite(x)||x<=0||x>1000000))throw Error('Enter 3–200 positive times in ms, up to 1,000,000 each.');
 let stat=v=>j?quant(sorted(v),.5):avg(v),b=seq(4000,()=>stat(seq(a.length,()=>a[Math.floor(r()*a.length)]))),v=sorted(b);
 return ['Original '+(j?'median ':'mean ')+fmt(stat(a))+' ms · middle 95% from '+fmt(quant(v,.025))+' to '+fmt(quant(v,.975))+' ms.',hist(b,v[0],v.at(-1),'Time (ms)  /  resamples per bin'),['replicate','ms'],b.map((x,k)=>[k+1,x])]
 }
 if(i===2){
 let test=(d,k)=>j?d[0]>19:k%5===4,train=cars.filter((d,k)=>!test(d,k)),check=cars.filter(test),models=[fit(train,false),fit(train,true)];
 let score=models.map(m=>avg(check.map(([x,y])=>Math.abs(y-m.predict(x)))));
 let msg='Training '+train.length+' · test '+check.length+'. '+models.map((m,k)=>(k?'Curve':'Line')+' MAE '+fmt(score[k])+' ft, r = '+m.r.toFixed(3)+', fit '+fmt(m.a)+' + '+m.b.toFixed(4)+(k?' × speed²':' × speed')).join('. ')+'.';
 let chart=plot(0,28,-20,140,'Speed (mph)  /  stopping distance (ft)',(X,Y)=>models.map((m,k)=>line(seq(85,t=>[4+t/4,m.predict(4+t/4)]),X,Y,k?red:teal,k?'7 4':'none')).join('')+cars.map(([x,y],k)=>test(cars[k],k)?'<path fill="'+red+'" d="M'+X(x)+' '+(Y(y)-6)+'l6 6 -6 6 -6 -6z"/>':'<circle fill="'+teal+'" cx="'+X(x)+'" cy="'+Y(y)+'" r="4"/>').join(''));
 return [msg,chart,['row','mph','feet','test','linear','squared'],cars.map(([x,y],k)=>[k+1,x,y,+test(cars[k],k),...models.map(m=>m.predict(x))])]
 }
 if(i===3){
 let a=[[[90/110,98/110]],[[1,.91],[.8,.7]],[[.9,.805]]][j],rows=a.map(([x,y],k)=>[j===1?['Easy','Hard'][k]:j?'Equal mix':'Pooled',100*x,100*y]);
 return [j===0?'B leads overall. Did both robots face the same routes?':j===1?'A wins on each route. A faced 100 hard runs and B only 10.':'At equal weights A leads by 9.5 percentage points.',rows.map(([t,x,y])=>'<b>'+t+'</b>'+[x,y].map((v,k)=>'<div class="bar" style="width:'+v+'%;background:'+(k?red:teal)+'">'+(k?'B':'A')+' '+v.toFixed(1)+'%</div>').join('')).join(''),['mix','A_percent','B_percent'],rows]
 }
 if(i===4){
 let a=seq(64,k=>sum([2,3,1,4,2,3].map((x,l)=>k>>l&1?x:-x))),v=j===2?9:15,count=a.filter(x=>Math.abs(x)>=v).length,k=(Math.floor(r()*64)+17)%64;
 return [j?'Observed mean '+fmt(v/6)+' s · '+count+' of 64 equally extreme or more · two-sided p = '+pct(count/64):'One shuffled mean is '+fmt(a[k]/6)+' s. Compare the original 2.50 s. Try all assignments next.',j?hist(a.map(x=>x/6),-2.5,2.5,'Mean saving (s)  /  assignments per bin',16):'', ['pattern','mean_seconds'],j?a.map((x,k)=>[k,x/6]):[[k,a[k]/6]]]
 }
 if(i===5){
 let m=j?527:1,alpha=j===2?.05/m:.05,b=seq(2000,()=>toss(m,alpha,r));
 return ['Screens with a false flag · '+pct(b.filter(x=>x>0).length/b.length)+' observed, '+pct(1-(1-alpha)**m)+' theoretical. Average flags '+fmt(avg(b))+'.',hist(b,0,Math.max(4,...b)+1,'Flags  /  screens per bin',Math.max(4,...b)+1),['screen','flags'],b.map((x,k)=>[k+1,x])]
 }
 let p=+$('base').value/100,c=+$('cost').value,a=risks(p,c),k=+$('cut').value;
 if(!Number.isInteger(k)||k<0||k>101||!$('cut').value)throw Error('Choose an integer from 0 to 101.');
 if(j===1){k=best(a)[0];$('cut').value=k}
 let [,fa,miss,loss]=a[k],msg='Cutoff '+k+' · false alarms '+pct(fa)+' · misses '+pct(miss)+' · power '+pct(1-miss)+' · cost '+loss.toFixed(4)+' per batch.';
 let chart=plot(0,101,0,Math.max(...a.map(x=>x[3]))*1.05,'Red cutoff  /  expected cost per batch',(X,Y)=>line(a.map(x=>[x[0],x[3]]),X,Y)+'<circle fill="'+red+'" cx="'+X(k)+'" cy="'+Y(loss)+'" r="6"/>');
 if(j===2){
 let b=seq(2000,l=>[l+1,l<1000?.5:.65,toss(100,l<1000?.5:.65,r)]);
 msg+=' In 1,000 batches per source we saw '+b.slice(0,1000).filter(t=>t[2]>=k).length+' false alarms and '+b.slice(1000).filter(t=>t[2]<k).length+' misses.';
 return [msg,chart,['batch','source','reds'],b]
 }
 return [msg,chart,['cutoff','false_alarm','miss','cost'],a]
}
let last;
function show(i,j){
 let seed=+$('seed').value;
 try{
 if(!Number.isInteger(seed)||seed<1||seed>4294967295)throw Error('Enter a whole-number seed from 1 to 4294967295.');
 let [msg,chart,cols,rows]=compute(i,j,rng(seed));
 $('read').textContent=topics[i].read[j];$('output').textContent=msg;$('plot').innerHTML=chart;$('why').hidden=false;$('why').open=false;
 const settings=Array.from($('inputs').querySelectorAll('input,select')).map(e=>[e.id,e.value]);
 last={lab:i+1,action:j+1,seed,settings,msg,cols,rows};$('save').disabled=false
 }catch(e){clearRun();$('output').textContent=e.message}
}
function clearRun(){$('read').textContent='';last=null;$('output').textContent='Make a prediction, then choose a trial.';$('plot').innerHTML='';$('why').hidden=true;$('save').disabled=true}
function selectLab(){
 let i=topics.findIndex(t=>t.id===location.hash.slice(1));if(i<0)i=0;
 let t=topics[i];$('title').textContent=t.title;$('setup').innerHTML=t.setup;$('check').innerHTML=t.check;$('question').textContent=t.q;$('inputs').innerHTML=t.inputs;
 $('buttons').replaceChildren();t.buttons.split('|').forEach((label,j)=>{let b=document.createElement('button');b.textContent=label;b.onclick=()=>show(i,j);$('buttons').append(b)});
 $('explain').textContent=t.more;$('math').textContent=t.math;$('transfer').textContent=t.transfer;
 document.querySelectorAll('.tabs a').forEach((a,k)=>a.setAttribute('aria-current',k===i?'page':'false'));
 $('note').value=t.note||'';$('note').oninput=()=>t.note=$('note').value;
 $('next').href='#'+topics[(i+1)%topics.length].id;$('next').textContent=i===6?'Return to sampling →':'Next · '+topics[i+1].label+' →';clearRun()
}
function save(){
 if(!last)return;
 let clean=x=>'"'+String(x).replace(/"/g,'""')+'"';
 let rows=[['ATLAS','Inquiry 2.1'],['lab',last.lab],['action',last.action],['seed',last.seed],...last.settings,['result',last.msg],['notes',"'"+$('note').value],[],last.cols,...last.rows];
 let a=document.createElement('a');a.href=URL.createObjectURL(new Blob([rows.map(row=>row.map(clean).join(',')).join('\r\n')],{type:'text/csv'}));a.download='atlas-'+last.lab+'-'+last.seed+'.csv';a.click();setTimeout(()=>URL.revokeObjectURL(a.href),2000)
}
window.onhashchange=selectLab;$('inputs').oninput=clearRun;$('seed').oninput=clearRun;
$('fresh').onclick=()=>{$('seed').value=1+Math.floor(Math.random()*4294967294);clearRun()};$('save').onclick=save;selectLab();
