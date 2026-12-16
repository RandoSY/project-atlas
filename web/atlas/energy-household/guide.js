const lessons=[
['Where did yesterday’s energy go?','Find one electricity bill and a travel log covering the same dates. Remove names and addresses. Divide grid kWh and gallons by days. Use the example rates until you have actual rates.','Multiply daily gallons by 33.7. Draw two bars for purchased energy. If you have gas heat or another fuel, list it separately as missing from the electric heating model.','Which purchase is invisible on the electric bill?'],
['A light or a trip?','Start at Reset. Write down energy used. Remove one lighting hour. Reset, then remove two miles. Try the same pair with an electric car.','Compare 90 W × 1 h = 0.09 kWh with 2 ÷ 25 × 33.7 = 2.696 kWh. Repeat with the actual combined wattage of your lamps.','How many lamp-hours equal the energy of one mile? Specify lamp power.'],
['Where does the heat escape?','Put a sealed bottle of warm water in the model house. Close the door and measure indoor and room temperature every minute for 15 minutes. Keep the probe off the bottle.','Plot indoor minus room temperature. Identify the time to halve the initial difference, or report that it took longer than the trial.','Why would a warmer room change the raw cooling curve?'],
['Is insulation worth buying?','Repeat with a removable felt layer. Match water volume, starting temperature, location and door position. Alternate covered and bare trials.','Compare the fraction of initial temperature difference remaining after ten minutes. In the simulator, reduce heat loss from 200 to 160 W/°C as a separate hypothesis.','Can your small house establish a full-size saving? Identify one scale effect.'],
['Can the house regulate itself?','Use the house temperature display. Choose two reachable thresholds above room temperature. Open the window or run the fan above the upper threshold. Close or stop below the lower. Keep the previous state in between.','Log temperature, fan state and changes every 10 seconds. Compare with one switching threshold using matched warm bottles. Count switches and time outside the band.','Does a wider gap reduce switching at the expense of comfort?'],
['Can the panel pay for its own motion?','Mark five positions along a lamp arc at equal radius. Hold each for one minute, then return to the start. Follow the tracker guide. Use one panel, one load and identical timing in fixed and moving runs.','Enter gross Wh and extra controller Wh on the meter bench. Repeat in reverse order. Record lux as context only. Try a longer delay between corrections.','Does the sign of the net gain survive repeated runs and meter uncertainty?'],
['What does one metre cost?','Mark a straight 2 m track. Measure the robot at the pack. Record a stationary trial, then three traversals with identical payload and speed setting. Use the actual path length.','Calculate total mWh/m. For a second estimate subtract idle power × trip hours before dividing by distance. Compare two AA robots on the same surface.','Which figure belongs in the family budget? Explain what idle subtraction removes.'],
['Should we combine errands?','Use the triangle on the meter bench. Command the robot with its own controller or guide it through each stop. Pause five seconds at each destination. Run separate errands and a combined loop.','Alternate A/B, B/A, A/B. Record distance, completion, energy and time. Find the mean and range of the three paired savings. Count turns and retries.','Could a shorter trip use more energy per metre but less per delivery?'],
['When should the car charge?','Choose Electric, 6 pm and Set baseline. Switch to 10 am with the same travel and sun. Move the hour slider across noon and evening.','Compare purchased energy, total use, exports and dollars. Download the CSV. Sum hourly grid values once per scenario. Daily totals repeat in each row.','Would this work if the car were parked at school at noon?'],
['Can the family ride out an outage?','Export a day. Select three consecutive evening hours, zero the available grid and list essential loads. Assume a battery begins with 2 kWh usable and no charging during the outage.','Subtract essential hourly kWh from storage. Mark the first unmet load, never letting storage go negative. Try a second plan with fewer lamps. Check that peak power also fits the chosen inverter.','What fails first, stored energy or available power?'],
['Can a forecast beat a timer?','Make six weather cards with 1, 2, 3, 4, 5 and 6 full-sun hours. Shuffle. Compare evening charging with a rule that chooses daytime if the previous day exceeded three sun hours. Begin with evening.','Use the same six days for both policies. An AI assistant may suggest a third rule before the cards are revealed. Record total cost and days when the vehicle was unavailable.','Does the rule beat an always-daytime policy on a fresh sequence?'],
['What should this family do?','Read the brief below. State your constraints before opening the controls. Assign one person to challenge the evidence.','Compare the cheapest feasible plan with the greatest energy reduction. Include up-front cost, uncertainty, an unsuccessful trial and the trade-off you rejected.','Which single new measurement could reverse your recommendation?']
];
$('labs').innerHTML=lessons.map(([title,run,measure,decide],i)=>'<details '+(i?'':'open')+'><summary>'+String(i+1).padStart(2,'0')+' &nbsp; '+title+'</summary><p><b>Try it.</b> '+run+'</p><p><b>Evidence.</b> '+measure+'</p><p><b>Decide.</b> '+decide+'</p></details>').join('');
function tab(){
 const key=['day','robot','bench','lessons','method'].includes(location.hash.slice(1))?location.hash.slice(1):'day';
 document.querySelectorAll('main>section').forEach(el=>el.hidden=el.id!==key);
 document.querySelectorAll('main>nav a').forEach(a=>{if(a.hash==='#'+key)a.setAttribute('aria-current','page');else a.removeAttribute('aria-current')});
}
window.addEventListener('hashchange',tab);tab();
let closed=[];
window.addEventListener('beforeprint',()=>{closed=[...document.querySelectorAll('#labs details:not([open])')];closed.forEach(d=>d.open=true)});
window.addEventListener('afterprint',()=>closed.forEach(d=>d.open=false));
$('print').onclick=()=>window.print();
// Coordinates in metres, north at the top. Commands finish on arrival home.
fields('calibration',[['speed','Drive (m/s)',.25,3,.01],['spin','Pivot (°/s)',90,720,1],['driveW','Driving (W)',1.8,100],['turnW','Turning (W)',2,100],['idleW','Waiting (W)',.25,100]]);
function route(loop){
  let state={x:0,y:0,angle:0,t:0,wh:0,d:0};
  const steps=[];
  function add(cmd,value,secs,watts,dx=0,dy=0,turn=0){
    const end={x:state.x+dx,y:state.y+dy,angle:state.angle+turn,t:state.t+secs,wh:state.wh+watts*secs/3600,d:state.d+Math.hypot(dx,dy)};
    steps.push({cmd,value,secs,watts,start:state,end});state=end;
  }
  function move(x,y){
    x*=n('scale');y*=n('scale');
    const d=Math.hypot(x,y);
    add('Drive cm',d*100,d/n('speed'),n('driveW'),x,y);
  }
  function turn(a){add(a>0?'Right deg':'Left deg',Math.abs(a),Math.abs(a)/n('spin'),n('turnW'),0,0,a)}
  function wait(){add('Wait s',5,5,n('idleW'))}
  move(0,3);wait();
  if(loop){
    const heading=90+Math.atan2(3,4)*180/Math.PI;
    turn(heading);move(4,-3);wait();turn(270-heading);
  }else{
    turn(180);move(0,-3);turn(-90);move(4,0);wait();turn(180);
  }
  move(-4,0);
  return {steps,...state};
}
let plans,elapsed=0,frame=0,previousTime;
const point=s=>[65+90*s.x/n('scale'),300-90*s.y/n('scale')];
const selected=()=>plans[n('trip')];
function drawRoute(){
  const r=selected(),done=elapsed>=r.t;
  const active=r.steps.find(s=>s.end.t>elapsed)||r.steps.at(-1);
  const fraction=Math.min(1,(elapsed-active.start.t)/active.secs);
  const state={};
  for(const k in active.start)state[k]=active.start[k]+fraction*(active.end[k]-active.start[k]);
  $('bot').setAttribute('transform','translate('+point(state)+') rotate('+state.angle+')');
  $('driven').setAttribute('d','M65 300 '+r.steps.filter(s=>s.end.t<=elapsed).map(s=>'L'+point(s.end)).join(' ')+' L'+point(state));
  $('progress').textContent=(done?'Home · complete':active.cmd+' '+Number(active.value.toFixed(2)))+'  /  '+elapsed.toFixed(1)+' s  /  '+fmt(state.d)+' m  /  '+(1000*state.wh).toFixed(2)+' mWh';
}
function pause(){cancelAnimationFrame(frame);frame=0;$('run').textContent='Run at 5×'}
function tick(time){
  elapsed=Math.min(selected().t,elapsed+5*(time-previousTime)/1000);previousTime=time;drawRoute();
  if(elapsed>=selected().t)pause();else frame=requestAnimationFrame(tick);
}
function rewind(){
  pause();elapsed=0;
  const invalid=!!$('calibration').querySelector(':invalid');
  for(const id of ['run','step','commands'])$(id).disabled=invalid;
  if(invalid){$('prediction').textContent='Correct the highlighted values.';return}
  plans=[route(false),route(true)];
  $('plan').setAttribute('d',n('trip')?'M65 300V30L425 300H65':'M65 30V300H425');
  $('prediction').textContent=plans.map((r,i)=>(i?'Loop':'Separate')+' · '+r.d+' m · '+fmt(r.wh*1000)+' mWh').join('. ')+'.';
  $('program').textContent=selected().steps.map(s=>s.cmd+' '+Number(s.value.toFixed(2))).join(' → ');
  drawRoute();
}
$('run').onclick=()=>{if(frame)return pause();if(elapsed>=selected().t)elapsed=0;previousTime=performance.now();frame=requestAnimationFrame(tick);$('run').textContent='Pause'};
$('step').onclick=()=>{pause();elapsed=selected().steps.find(s=>s.end.t>elapsed)?.end.t??0;drawRoute()};
$('commands').onclick=()=>download('robot-routes.csv',['route,step,command,value,seconds,power_W,cumulative_mWh',...plans.flatMap((r,i)=>r.steps.map((s,j)=>[i?'loop':'separate',j+1,s.cmd,s.value.toFixed(4),s.secs.toFixed(4),s.watts,(1000*s.end.wh).toFixed(5)].join(',')))].join('\n'));
$('rewind').onclick=rewind;
$('robot').oninput=rewind;
window.addEventListener('hashchange',pause);
rewind();
