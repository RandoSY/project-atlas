const $=s=>document.querySelector(s),names=['Thirsty Plant','Living Factory','Invisible Boundary','Acorn to Oak']
const table=(cols,rows)=>'<table><tr>'+cols.map(c=>'<th>'+c+'</th>').join('')+'</tr>'+rows.map(r=>'<tr>'+r.map(v=>'<td>'+v+'</td>').join('')+'</tr>').join('')+'</table>'
const intro=l=>'<h2>'+l.q+'</h2><p>'+l.story+'</p><aside><b>Predict first</b> · '+l.predict+'</aside>'
const method=l=>'<h3>Gather</h3>'+l.kit+'<ol>'+l.steps.map(s=>'<li>'+s+'</li>').join('')+'</ol>'
const analysisBlock=l=>'<h3>Make sense of the numbers</h3><p>'+l.math+'</p><aside><b>Worked example · invented numbers</b><br>'+l.example+'</aside><h3>How much evidence is enough?</h3><p>'+l.limit+'</p>'
const challenge=l=>'<p><b>Optional instrument</b> · '+l.sensor+'</p><p><b>Challenge AI</b> · '+l.ai+'</p><p><b>Try a new setting</b> · '+l.transfer+'</p><a href="'+l.url+'">'+l.source+'</a>'
const art=(l,i)=>'<img src="'+i+'.svg" alt="'+['Matched covered pots on scales, one with a leafy plant','Ruler against a straight-sided container with starting height marked','Four cups with zero to three grams of salt per 100 grams of solution','Tree taking in carbon dioxide at leaves and water at roots'][i]+'">'
labs.forEach((l,i)=>{
 let b=document.createElement('button')
 b.textContent='0'+(i+1)+'  '+names[i];b.onclick=()=>location.hash='lab'+(i+1);$('#choices').append(b)
 let title='<small>PROJECT ATLAS &nbsp; / &nbsp; LIVING SYSTEMS &nbsp; / &nbsp; 0'+(i+1)+' &nbsp; · &nbsp; '+l.title+'</small>'
 $('#paper').innerHTML+='<section>'+title+intro(l)+art(l,i)+'<b>'+l.time+'</b>'+method(l)+'<p>Prediction and reason _________________________________________________</p></section><section>'+title+' &nbsp; / &nbsp; Record<h2>What changed?</h2><p>Name ____________________ &nbsp; Date __________ &nbsp; Trial ID ______ &nbsp; Scale division ______</p>'+table(l.columns,Array.from({length:6},()=>['','','','']))+'<p>Copy for each repeat. Record any spills, surprises or changes in conditions.</p>'+analysisBlock(l)+challenge(l)+'<h3>My claim, supporting numbers and one doubt</h3><p>___________________________________________________________________________</p><p>___________________________________________________________________________</p><small>Randall S. Young, Ed.S. · ATLAS 1.0 · AI-assisted · Physical validation pending · '+(2*i+2)+' / 8</small></section>'
})
function show(){
 let i=['#lab1','#lab2','#lab3','#lab4'].indexOf(location.hash);if(i<0)i=0
 let l=labs[i], [min,max,step,start]=l.range
 document.querySelectorAll('#choices button').forEach((b,j)=>b.setAttribute('aria-pressed',i===j))
 $('#work').innerHTML='<article class="grid"><div><small>'+l.title+' · '+l.time+'</small>'+intro(l)+'</div>'+art(l,i)+'</article><details><summary>1 · Run the physical investigation</summary>'+method(l)+table(l.columns,[["","","",""]])+'<p>Use the printable guide below to record observations.</p></details><article><small>2 · SIMULATION ONLY &nbsp; / &nbsp; NO MEASURED DATA</small><div class="grid"><div><h2>'+l.y+'</h2><label for="slider">'+l.knob+'</label> &nbsp; <output for="slider"></output><input id="slider" type="range" min="'+min+'" max="'+max+'" step="'+step+'" value="'+start+'"><p>'+l.note+'</p><p id="result" aria-live="polite"></p><button id="save">Save model CSV</button> <button id="reset">Reset</button></div><div id="plot"></div></div><details><summary>Read the plotted numbers</summary><div id="values"></div></details></article><details><summary>3 · Calculate and question the result</summary>'+analysisBlock(l)+'</details><details><summary>4 · Extend the investigation</summary>'+challenge(l)+'</details>'
 let s=$('#slider'),rows
 function draw(){
 let v=+s.value;$('output').textContent=v
 rows=Array.from({length:[5,7,7,6][i]},(_,k)=>{let x=k*[1,10,.5,20][i];return [x,+([(v-.25)*x,30+40*v/100*(1-Math.exp(-x/30)),8*(v-x),x*v/100*44/12][i]).toFixed(3)]})
 let [lo,hi]=[[-2,20],[25,75],[-24,24],[0,210]][i],X=x=>60+x*356/rows.at(-1)[0],Y=y=>214-180*(y-lo)/(hi-lo)
 let svg='<svg viewBox="0 0 450 270" role="img" aria-label="Simulated '+l.y+' against '+l.x+'. Values in table below." fill="#173c40" font-size="14"><text x="60" y="18">'+l.y+'</text>'
 for(let k=0;k<=4;k++){let y=lo+k*(hi-lo)/4;svg+='<path d="M60 '+Y(y)+'h356" stroke="#c7d6d6"/><text x="52" y="'+(Y(y)+5)+'" text-anchor="end">'+y+'</text>'}
 if(lo<=0)svg+='<path d="M60 '+Y(0)+'h356" stroke="#7d5829" stroke-dasharray="5 3"/>'
 svg+='<polyline stroke="#117062" stroke-width="3" fill="none" points="'+rows.map(([x,y])=>X(x)+','+Y(y)).join(' ')+'"/>'
 for(let [x,y] of rows)svg+='<circle cx="'+X(x)+'" cy="'+Y(y)+'" r="5" fill="#126758"/><text x="'+X(x)+'" y="236" text-anchor="middle">'+x+'</text>'
 $('#plot').innerHTML=svg+'<text x="238" y="262" text-anchor="middle">'+l.x+'</text></svg>'
 $('#values').innerHTML=table([l.x,l.y],rows)
 $('#result').textContent=['Net rate = '+(v-.25)+' g/h over four hours.','First 10 minutes gain '+(rows[1][1]-30).toFixed(2)+' mm. Last 10 gain '+(rows.at(-1)[1]-rows.at(-2)[1]).toFixed(2)+' mm.','Zero net change at '+v+'% salt.','100 kg of dry wood stores '+v+' kg carbon, equivalent to '+rows.at(-1)[1].toFixed(1)+' kg CO₂.'][i]
 }
 s.oninput=draw;$('#reset').onclick=()=>{s.value=start;draw()}
 $('#save').onclick=()=>{let a=document.createElement('a');a.download='model-'+(i+1)+'.csv';a.href='data:text/csv;charset=utf-8,'+encodeURIComponent([[l.x,'Simulated '+l.y],...rows].map(r=>r.join(',')).join('\n'));a.click()}
 draw()
}
window.addEventListener('hashchange',show);show()
