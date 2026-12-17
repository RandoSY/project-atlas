// Illustrative readings are kept separate from the learner's measurements.
const cases = [
  {
    heading:'Where does the water cross the boundary?',
    context:'Draw an imaginary box around the pot, saucer and entire plant. A root takes up a drop. The drop travels up tiny tubes in the stem called xylem. Would the scale notice? The drop is still inside the box. Now imagine it evaporating inside a leaf and drifting out through a pore. This time it leaves the box.',
    look:'The foil slows evaporation from the soil. The second pot estimates how much water could still escape without any leaves. The two pots can start at different masses. Follow how much each one loses.',
    rows:[[0,842,715],[1,840.4,714.8],[2,838,714.5],[3,835.1,714.2],[4,833,714]],
    prompt:'At hour 4 the plant assembly has lost 9 g. How much loss remains after allowing for the other pot?',
    choices:['9 g','8 g','1 g'],
    hints:['That includes loss the uncovered gaps might explain. Check the second scale.','Yes. The bare pot lost 1 g. That leaves an estimated 8 g over 4 h, or 2 g/h on average. Compare hours 1 and 3. Was the rate constant?','That is the loss from the bare pot. Subtract it from the planted pot’s loss.'],
    check:'Suppose the planted pot loses 0.3 g and the bare pot loses 0.2 g. Replacing the same pot on the scale gives a spread of 0.2 g. Would you claim a difference?',
    answer:'The 0.1 g difference is smaller than the spread on a single pot. Record it as inconclusive. Check for contact with a wall or a leaf resting on the bench. Repeat over a longer interval under comparable conditions.',
    next:'Swap the positions of the pots on a second day. If the larger loss follows the sunny position, what else could explain your first result?',
    claim:'Over ___ h the planted pot lost ___ g and the control lost ___ g. The difference of ___ g suggests ___. I would check ___ before attributing it all to leaves.'
  },{
    heading:'Read the bubbles through the wall',
    context:'Think of a bubble as a tiny balloon. Gas can stretch the dough around it, or it can slip out. A ruler sees only the change in the outside shape. Imagine two doughs making the same amount of gas. Which would rise farther if one let more gas escape?',
    look:'Trace the dashed starting line in the drawing above. Read where the dough meets the wall. A dome can grow taller in the middle without moving much at the edge. A bowl that widens toward the rim also needs more dough for each extra millimeter of height.',
    rows:[[0,30],[10,36],[20,40],[30,43],[40,45],[50,46],[60,46]],
    prompt:'When did the dough rise fastest in this example?',
    choices:['50–60 min','0–10 min','40–50 min'],
    hints:['It was tallest here, but both readings were 46 mm. Look for the biggest jump.','Yes. It gained 6 mm in 10 min, then 4 mm in the next 10. A line can climb while its slope gets smaller.','That interval added just 1 mm. Compare the first two marks.'],
    check:'Two observers call the same final height 45 and 47 mm. Can a 1 mm increase settle whether the dough was still expanding?',
    answer:'The observers disagree by 2 mm. Re-read the same images independently at a shared mark. Compare a longer interval. A flat reading could mean gas escaped as fast as it was trapped.',
    next:'Cover the time labels on three photographs. Have a partner put them in order and defend the order with ruler readings. Which two photographs are hardest to distinguish?',
    claim:'From ___ to ___ min the dough gained ___ mm. Its average rise rate was ___ mm/min. The ruler cannot tell me ___ because ___.'
  },{
    prompt:'A 10 g strip gains 1 g. A 20 g strip also gains 1 g. Which changed more relative to its starting mass?',
    choices:['The 20 g strip','The 10 g strip','Both changed equally'],
    hints:['Divide 1 by 20 and compare it with 1 divided by 10.','Exactly. A gain of 10% is twice a gain of 5%. Compare percentages across strips.','The grams match. The starting masses differ.'],
    check:'What if one strip still had a bead of water on it?',
    answer:'The scale would count that drop as part of the strip. A small loss could even look like a gain. Repeat with consistent blotting and compare all three replicates.'
  },{
    prompt:'A tray weighs 5 g. With fresh leaves it weighs 25 g, and after drying it weighs 13 g. What fraction of the original leaf mass disappeared?',
    choices:['48%','60%','40%'],
    hints:['That includes the tray in your starting mass.','Correct. The leaves went from 20 g to 8 g. The 12 g loss was 60% of the starting leaf mass.','That fraction remained. How much disappeared?'],
    check:'Is the remaining 8 g all carbon?',
    answer:'The leaves still contain oxygen, hydrogen, minerals and some moisture. Drying alone cannot tell us their carbon fraction. The wood model needs a separate assumption.'
  }
]
function evidence(i){
  const c=cases[i], box=document.createElement('article')
  box.innerHTML=(i<2? `<small>LOOK CLOSER</small><h2>${c.heading}</h2><div class="grid"><p>${c.context}</p><aside>${c.look}</aside></div>
    <h3>Replay an invented trial</h3><p>Move the time marker. Watch what changes between readings.</p>
    <div class="grid"><div id="frame"></div><div><label for="clock" id="stamp"></label><input id="clock" type="range" min="0" max="${c.rows.length-1}" value="1"><p id="change" aria-live="polite"></p></div></div>
    ${table(labs[i].columns.slice(0,i?2:3),c.rows)}`:'<small>TRY AN INVENTED EXAMPLE</small>')+
    `<h3>${c.prompt}</h3><div class="row">${c.choices.map(x=>'<button>'+x+'</button>').join('')}</div><p role="status"></p>
    <details><summary>${c.check}</summary><p>${c.answer}</p></details>`
  box.querySelectorAll('button').forEach((b,k)=>b.onclick=()=>{
    box.querySelectorAll('button').forEach(a=>a.setAttribute('aria-pressed',a===b))
    box.querySelector('[role=status]').textContent=c.hints[k]
  })
  if(i>=2){
    const sample=document.createElement('div')
    sample.innerHTML=i===2?
      '<small>BROWSER INVESTIGATION · INVENTED READINGS</small><h2>Find the change of direction</h2><p>Each strip began at 10.0 g. These are final masses after the same soak. Predict which row contains the first average loss.</p>'+
      table(['Salt','Strip A (g)','Strip B (g)','Strip C (g)'],[['0%',10.9,11,11.1],['1%',10.1,10.2,10.3],['2%',9.3,9.4,9.5],['3%',8.6,8.7,8.8]])+
      '<p>Subtract 10 g from each value, divide by 10 g and multiply by 100. Average the three percentages in each row. Between which two salt levels did the sign change?</p><details><summary>Check your four means</summary><p>+10%, +2%, −6% and −13%. From +2 to −6 is a drop of 8 points. Zero is 2/8 of the way from 1% to 2% salt, about 1.25%. Try that setting in the model. At 3% it predicts −14%. Does a one-point mismatch surprise you?</p></details>':
      '<small>BROWSER INVESTIGATION · INVENTED READINGS</small><h2>What left the tray?</h2><p>Imagine three trays of fallen leaves. Each empty tray weighs 5 g. The readings include the tray. Find the leaf mass on the first and last day.</p>'+
      table(['Day','Tray A (g)','Tray B (g)','Tray C (g)'],[[0,25,25,25],[1,18,19,17],[2,13,14,12],[3,13,14,12],[4,13,14,12]])+
      '<p>Which tray lost the greatest percentage? What happened over the last two intervals? Can you use those results to choose a carbon fraction for wood?</p><details><summary>Compare the three trays</summary><p>All began with 20 g of leaves. They finished with 8, 9 and 7 g. Losses were 60%, 55% and 65%. Tray C lost the largest fraction. The last readings match at the displayed precision. Remaining material can still contain water. Now try 40% and 50% carbon in the separate wood model. These are assumptions, independent of the tray readings.</p></details>'
    box.prepend(sample)
  }
  $('#work article').after(box)
  if(i>1)return
  const clock=$('#clock')
  clock.oninput=()=>{
    const k=+clock.value,[t,a,b]=c.rows[k], prev=c.rows[Math.max(0,k-1)]
    $('#stamp').textContent='Elapsed time · '+t+(i?' min':' h')
    box.querySelectorAll('tr').forEach((r,j)=>r.style.background=j===k+1?'#ffedbe':'')
    let picture=''
    if(i===0){
      picture=[842-a,715-b].map((loss,j)=>{
        const y=160-loss*13,x=42+190*j
        return `<rect x="${x}" y="30" width="124" height="130" rx="5" fill="#e4eeea"/><rect x="${x}" y="${y}" width="124" height="${loss*13}" fill="${j?'#a05b18':'#12766d'}"/><text x="${x+62}" y="${y-7}">${loss.toFixed(1)} g</text><text x="${x+62}" y="184">${j?'Bare':'Planted'} pot loss</text>`
      }).join('')
      $('#change').textContent='Corrected loss so far · '+((842-a)-(715-b)).toFixed(1)+' g.'+(k?' This hour added '+((prev[1]-a)-(prev[2]-b)).toFixed(1)+' g.':'')
    }else{
      const y=175-3*a
      picture=`<path d="M78 18V175H264V18" fill="#edf4ef" stroke="#185256" stroke-width="3"/><path d="M80 174V${y}q91 -24 182 0V174Z" fill="#efba67"/>
        <path d="M80 85H264" stroke="#784414" stroke-width="2" stroke-dasharray="6 4"/><text x="165" y="112">Start · 30 mm</text>
        ${Array.from({length:11},(_,n)=>'<path d="M270 '+(175-15*n)+'h12" stroke="#183c40"/><text x="300" y="'+(180-15*n)+'">'+5*n+'</text>').join('')}
        <path d="M251 ${y}H285" stroke="#a33129" stroke-width="4"/><text x="357" y="${y+5}" fill="#922f20">${a} mm</text>`
      $('#change').textContent='Total gain · '+(a-30)+' mm.'+(k?' Last 10 min · '+(a-prev[1])+' mm, or '+((a-prev[1])/10).toFixed(1)+' mm/min.':'')
    }
    $('#frame').innerHTML='<svg viewBox="0 0 410 200" aria-hidden="true" text-anchor="middle" fill="#163e40" font-size="16" font-weight="600">'+picture+'</svg>'
  }
  clock.oninput()
}
const records=[[],[]]
function notebook(i){
  if(i>1)return
  const l=labs[i], c=cases[i], raw=l.columns.slice(0,i?2:3), data=records[i]
  const panel=document.createElement('details')
  panel.innerHTML=`<summary>Record your own measurements</summary><p>Enter elapsed ${i?'minutes and height at the wall':'hours and the two complete masses'}. Begin at time zero. Use actual times if you miss a reading. Save your CSV before leaving or reloading this page.</p>
    <form>${raw.map((name,j)=>'<label>'+name+'<input type="number" name="v'+j+'" min="0" step="any" required></label>').join('')}<button>Add reading</button></form>
    <p role="alert"></p><div class="entries"></div><p class="summary" aria-live="polite"></p>
    <div class="row"><button id="undo">Undo last</button><button id="export">Save observations CSV</button></div>
    <h3>Write your conclusion</h3><aside>${c.claim}</aside><p>${c.next}</p>`
  $('#work details').after(panel)
  const form=panel.querySelector('form'),inputs=Array.from(form.querySelectorAll('input')),msg=panel.querySelector('[role=alert]')
  const refresh=()=>{
    msg.textContent=''
    panel.querySelector('.entries').innerHTML=table(l.columns,data)
    $('#undo').disabled=$('#export').disabled=!data.length
    panel.querySelector('.summary').textContent=data.length<2?'Add at least two readings to compare.':i?
      'Mean rise over the full trial · '+((data.at(-1)[1]-data[0][1])/data.at(-1)[0]).toFixed(3)+' mm/min. The table shows each interval separately.':
      'Mean corrected loss · '+(data.at(-1)[3]/data.at(-1)[0]).toFixed(3)+' g/h. Keep a negative result and check the control.'
    inputs[0].value=data.length?'':0
  }
  form.onsubmit=e=>{
    e.preventDefault()
    const row=inputs.map(el=>el.valueAsNumber),[t,a,b]=row,prev=data.at(-1)
    if(prev?t<=prev[0]:t!==0){msg.textContent=prev?'Time must increase. Undo the last row to correct it.':'Start at time zero.';return}
    if(row.slice(1).some(x=>x<=0)){msg.textContent='Use positive readings for the masses or height.';return}
    if(i)row.push(prev?+(a-prev[1]).toFixed(3):'—',prev?+((a-prev[1])/(t-prev[0])).toFixed(3):'—')
    else row.push(prev?+((data[0][1]-a)-(data[0][2]-b)).toFixed(3):0)
    data.push(row);form.reset();refresh();inputs[0].focus()
  }
  $('#undo').onclick=()=>{data.pop();refresh()}
  $('#export').onclick=()=>{
    const a=document.createElement('a')
    a.download=i?'dough-observations.csv':'plant-observations.csv'
    a.href='data:text/csv;charset=utf-8,'+encodeURIComponent([l.columns,...data].map(r=>r.join(',')).join('\n').replaceAll('—',''))
    a.click()
  }
  refresh()
}

const $=s=>document.querySelector(s),names=['Thirsty Plant','Living Factory','Invisible Boundary','Acorn to Oak']
const table=(cols,rows)=>'<table><tr>'+cols.map(c=>'<th>'+c+'</th>').join('')+'</tr>'+rows.map(r=>'<tr>'+r.map(v=>'<td>'+v+'</td>').join('')+'</tr>').join('')+'</table>'
const intro=l=>'<h2>'+l.q+'</h2><p>'+l.story+'</p><aside><b>Predict first</b> · '+l.predict+'</aside>'
const method=l=>'<h3>Gather</h3>'+l.kit+'<ol>'+l.steps.map(s=>'<li>'+s+'</li>').join('')+'</ol>'
const analysisBlock=l=>'<h3>Make sense of the numbers</h3><p>'+l.math+'</p><aside><b>Worked example · invented numbers</b><br>'+l.example+'</aside><h3>How much evidence is enough?</h3><p>'+l.limit+'</p>'
const challenge=l=>'<p><b>Optional instrument</b> · '+l.sensor+'</p><p><b>Challenge AI</b> · '+l.ai+'</p><p><b>Try a new setting</b> · '+l.transfer+'</p><a href="'+l.url+'">'+l.source+'</a>'
const art=(l,i)=>'<img src="'+i+'.svg" alt="'+['Matched covered pots on scales, one with a leafy plant','Dough rises above the dashed starting line. Read at the right wall beside the ruler.','Four cups with zero to three grams of salt per 100 grams of solution','Tree taking in carbon dioxide at leaves and water at roots'][i]+'">'
labs.forEach((l,i)=>{
 let b=document.createElement('button')
 b.textContent='0'+(i+1)+'  '+names[i];b.onclick=()=>location.hash='lab'+(i+1);$('#choices').append(b)
 let title='<small>PROJECT ATLAS &nbsp; / &nbsp; LIVING SYSTEMS &nbsp; / &nbsp; 0'+(i+1)+' &nbsp; · &nbsp; '+l.title+'</small>'
 $('#paper').innerHTML+='<section>'+title+intro(l)+art(l,i)+'<b>'+l.time+'</b>'+method(l)+'<p>Prediction and reason _________________________________________________</p></section><section>'+title+' &nbsp; / &nbsp; Record<h2>What changed?</h2><p>Name ____________________ &nbsp; Date __________ &nbsp; Trial ID ______ &nbsp; Instrument division ______</p>'+table(l.columns,Array.from({length:i===1?7:6},()=>['','','','']))+'<p>Copy for each repeat. Record any spills, surprises or changes in conditions.</p>'+analysisBlock(l)+challenge(l)+'<h3>My claim, supporting numbers and one doubt</h3><p>___________________________________________________________________________</p><p>___________________________________________________________________________</p><small>Randall S. Young, Ed.S. · ATLAS 1.1 · AI-assisted · Physical validation pending · '+(2*i+2)+' / 8</small></section>'
})
function show(){
 let i=['#lab1','#lab2','#lab3','#lab4'].indexOf(location.hash);if(i<0)i=0
 let l=labs[i], [min,max,step,start]=l.range
 document.querySelectorAll('#choices button').forEach((b,j)=>b.setAttribute('aria-pressed',i===j))
 $('#work').innerHTML='<article class="grid"><div><small>'+l.title+' · Browser first · Optional hands-on time · '+l.time+'</small>'+intro(l)+'</div>'+art(l,i)+'</article><details><summary>1 · Optional hands-on investigation</summary>'+method(l)+table(l.columns,[["","","",""]])+'<p>Use the printable guide below to record observations.</p></details><article><small>2 · SIMULATION ONLY &nbsp; / &nbsp; NO MEASURED DATA</small><div class="grid"><div><h2>'+l.y+'</h2><label for="slider">'+l.knob+'</label> &nbsp; <output for="slider"></output><input id="slider" type="range" min="'+min+'" max="'+max+'" step="'+step+'" value="'+start+'"><p>'+l.note+'</p><p id="result" aria-live="polite"></p><button id="save">Save model CSV</button> <button id="reset">Reset</button></div><div id="plot"></div></div><details><summary>Read the plotted numbers</summary><div id="values"></div></details></article><details><summary>3 · Calculate and question the result</summary>'+analysisBlock(l)+'</details><details><summary>4 · Extend the investigation</summary>'+challenge(l)+'</details>'
 evidence(i);notebook(i);lens(i)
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
const accounts=[
 'Draw the boundary around the whole pot. Water entering a root is an internal transfer. Water vapor escaping a leaf crosses the boundary. Which other gases could change the reading?',
 'Draw the boundary around the dough. A gas bubble expanding inside changes volume. Gas escaping into the room carries mass away. Can a ruler close the mass balance?',
 'Draw the boundary around a strip, then around the strip and solution together. Water entering the strip leaves the solution. What should the entire cup weigh if nothing evaporates or spills?',
 'Draw the boundary around the oak. Carbon enters in CO₂. Some leaves in CO₂ during respiration or in fallen leaves. If litter is included inside the boundary, which transfer becomes internal?'
]
function boundaryView(){
 const n=Number(document.querySelector('input[name=edge]:checked').value)
 const rows=[
  ['Open · Pot and plant','500 g','0 g','1 g','499 g','The vapor leaves the pot and plant. The scale under just the pot reads one gram less.'],
  ['Closed · Whole chamber','2,000 g','0 g','0 g','2,000 g','The pot and plant lose 1 g while the air gains 1 g. The outer scale sees no change. Light and heat can still cross the wall.'],
  ['Open · Vented chamber','2,000 g','4 g','5 g','1,999 g','Now imagine 4 g of air entering and 5 g of moist air leaving, including that gram of vapor. Count only what crosses the outer wall. Subtracting the leaf’s loss again would count it twice.']
 ]
 const [name,start,enter,leave,end,why]=rows[n]
 $('#boundaryView').innerHTML='<h3>'+name+'</h3><small>Illustrative masses over one interval · all other transfers of matter ignored</small><div class="balance">'+['At start','Entered','Left','At end'].map((label,i)=>'<div>'+label+'<br><strong>'+[start,enter,leave,end][i]+'</strong></div>').join('')+'</div><p>'+start+' + '+enter+' − '+leave+' = '+end+'</p><p>'+why+'</p>'
}
document.querySelectorAll('input[name=edge]').forEach(el=>el.onchange=boundaryView)
boundaryView()

const lenses=[
 ['Can a plant save water while the scale keeps falling?',
 'Imagine the air around the leaves gets drier. Water can escape faster. As water becomes scarce, pairs of guard cells can narrow the leaf pores. That slows the loss but also limits entry of CO₂ for making sugars.',
 'The scale tracks the whole pot. The plant’s water supply inside its tissues is the condition we care about. A pot can keep losing mass even while its leaves conserve water.',
 'If mass loss slows, did the pores narrow or did the air get more humid? What would you want to see?',
 'Compare records of humidity, pore width and leaf water status over the same period. Look for narrowing as water becomes scarce and reduced loss under otherwise similar conditions. A bare pot helps estimate evaporation but cannot show the pores moving.',
 'Which matters more for this claim, pot mass or water inside the leaf?'],
 ['Is the dough holding itself at a chosen height?',
 'Picture a sink with the tap running and the drain open. The water level can hold steady when the two flows match. Now picture the dough keeping as much new gas as it loses from existing bubbles.',
 'The ruler tracks the whole dough. Living yeast cells are inside it. A level top gives no direct reading of conditions inside a cell.',
 'If the height stops changing, what two stories could still fit the readings?',
 'Gas production might have slowed, or gas might still be forming and escaping. A separate record of gas escaping could help distinguish them. To argue that height is regulated, explain what would detect a change in height and act to reverse it.',
 'What could keep dough height steady without anything sensing height?'],
 ['Can water move when the scale shows zero change?',
 'Imagine ten people entering a room while ten leave. The head count stays the same. Water molecules can likewise cross a membrane both ways while the net transfer is zero.',
 'The strip’s mass tells you about the net result. A salt concentration where the strip neither gains nor loses mass is a balance point for this trial. Passive osmosis can account for a balance.',
 'A classmate calls the zero crossing the potato’s preferred salt level. What evidence is missing?',
 'The graph compares different strips in different cups. It never follows one cell correcting a disturbance. You would need evidence that the cell detects a change and adjusts its internal conditions in response. Even a return toward the starting value can have a passive explanation.',
 'Why is a zero crossing different from evidence of a corrective response?'],
 ['How can a tree grow and still keep something steady?',
 'An oak can add wood for decades while its leaves face a new water problem each afternoon. Zoom from the trunk to a single leaf. Closing pores can conserve water today while limiting carbon uptake for growth.',
 'A wood carbon budget tracks accumulation over years. A leaf drying on a tray has lost its connection to the roots. Neither measurement follows water regulation in a living tree.',
 'Which record would link this oak back to the first investigation?',
 'Pair changes in leaf water status with pore opening and air humidity through a dry afternoon and recovery. Ask which change came first. Comparing those records with annual wood gain connects two timescales without confusing them.',
 'What can change over years while a leaf regulates water over hours?']
]
const costs=[
 'Sunlight supplies much of the energy for evaporation. Guard cells use energy to move ions, changing the water they hold and the pore opening. The scale cannot tell you how much ATP they used.',
 'Yeast obtains usable energy from sugar during fermentation. Some chemical energy remains in ethanol and some energy disperses as heat. The height of a loaf cannot tell you the energy available to its cells.',
 'Water can move by osmosis without a cell spending ATP on each crossing. Living cells can spend ATP moving ions to maintain concentration differences. A mass change alone cannot separate those processes.',
 'Light supplies energy for building sugars. Some chemical energy stays in wood. Cells use some in respiration to support maintenance and growth, releasing heat. A carbon budget counts atoms. What else would you need to measure to make an energy budget?'
]
function lens(i){
 const [q,story,limit,test,reason]=lenses[i]
 const el=document.createElement('details')
 el.className='lens'
 el.innerHTML='<summary>Homeostasis · '+q+'</summary><p>'+story+'</p><aside>'+limit+'</aside><h3>'+test+'</h3><details><summary>Compare your reasoning</summary><p>'+reason+'</p></details><button class="transfer">Try the same question in a classroom →</button>'
 $('#work article').after(el)
 el.querySelector('.transfer').onclick=goBridge
 const energy=document.createElement('aside')
 energy.innerHTML='<b>Follow the energy</b> · '+costs[i]+'<details><summary>Move the boundary</summary>'+accounts[i]+'</details>'
 $('#work article').append(energy)
 energy.style.gridColumn='1 / -1'
 $('#focus').textContent=q
 $('#focus').onclick=()=>{el.open=true;el.scrollIntoView({block:'start'});el.querySelector('summary').focus({preventScroll:true})}
}
function rooms(){
 const outside=Number($('#weather').value)
 const enabled=$('#cool').checked
 let temp=22,passive=22,on=false,cycles=0
 const points=[],other=[]
 for(let t=0;t<=24;t++){
   points.push(temp);other.push(passive)
   if(t===24)break
   if(temp>=23)on=true
   if(temp<=21)on=false
   const running=enabled&&on
   if(running)cycles++
   temp+=.1*(outside-temp)-(running?1.2:0)
   passive+=.1*(outside-passive)
 }
 const X=t=>42+15*t,Y=v=>181-(v-18)*7
 const line=(a,color,dash)=>'<polyline fill="none" stroke="'+color+'" stroke-width="3" stroke-dasharray="'+dash+'" points="'+a.map((v,k)=>X(k)+','+Y(v)).join(' ')+'"/>'
 const label=(x,y,v)=>'<text x="'+x+'" y="'+y+'" text-anchor="middle">'+v+'</text>'
 $('#weatherValue').textContent=outside+' °C'
 $('#trace').innerHTML='<svg viewBox="0 0 430 228" role="img" aria-label="Classroom temperature over 24 steps. Results below." font-size="14" fill="#173c40"><rect x="42" width="360" y="'+Y(23)+'" height="14" fill="#b6e1c4"/>'+
 [20,25,30,35,40].map(v=>label(20,Y(v)+5,v)+'<path d="M42 '+Y(v)+'h360" stroke="#aac6bd"/>').join('')+
 line(points,'#075d57','none')+line(other,'#a74a16','6 5')+
 [0,6,12,18,24].map(t=>label(X(t),198,t)).join('')+label(220,220,'Model step')+'</svg>'
 $('#reading').textContent='After 24 steps · Room A '+passive.toFixed(1)+' °C · Room B '+temp.toFixed(1)+' °C. Cooling ran for '+cycles+' steps. '+(!enabled?'The lines overlap. Both rooms now behave alike.':cycles===0?'Neither room needed cooling. Try hotter air.':temp>24?'Even with cooling, heat enters too quickly. Try a milder day.':'Compare the small swings with the green band. A switch can respond only after a threshold is reached.')
 $('#bill').textContent='Room B · '+cycles+' kWh electricity used + '+3*cycles+' kWh heat removed from the room = '+4*cycles+' kWh released outdoors.'
 $('#series').innerHTML=table(['Step','A (°C)','B (°C)'],points.map((v,t)=>[t,other[t].toFixed(1),v.toFixed(1)]))
}
function goBridge(){$('#bridge').focus({preventScroll:true});$('#bridge').scrollIntoView()}
$('#jump').onclick=goBridge
$('#backLab').onclick=()=>{$('#choices button[aria-pressed=true]').focus({preventScroll:true});$('#choices').scrollIntoView()}
$('#weather').oninput=rooms
$('#cool').onchange=rooms
rooms()

window.addEventListener('hashchange',show);show()

