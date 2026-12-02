import {sample,halfTime} from './model.js';
const $=id=>document.getElementById(id);
const presets={basal:{b:.04,x0:0,desc:"A slow ordinary reaction provides the first product; initially X = 0."},none:{b:0,x0:0,desc:"No ordinary reaction and no initial product."},seed:{b:0,x0:.02,desc:"No ordinary reaction; both systems begin with 2% product."}};
let active='basal',rows=[];
const plot=$('plot'),strength=$('strength');
function render(){
 const c=Number(strength.value),{b,x0,desc}=presets[active];rows=sample(b,c,x0);
 $('strength-value').value=c.toFixed(2);$('conditions').textContent=desc;
 document.querySelectorAll('[data-preset]').forEach(btn=>btn.setAttribute('aria-pressed',String(btn.dataset.preset===active)));
 const X=t=>62+t/40*590,Y=x=>298-x*260;
 let svg='<title>Ordinary and autocatalytic product concentration over time</title><rect x="62" y="38" width="590" height="260" fill="#f9fbfa"/>';
 for(const v of [0,.25,.5,.75,1])svg+='<line x1="62" x2="652" y1="'+Y(v)+'" y2="'+Y(v)+'" stroke="#d5e1dd" '+(v===.5?'stroke-dasharray="5 4"':'')+'/><text x="53" y="'+(Y(v)+5)+'" font-size="13" text-anchor="end" fill="#536970">'+Math.round(v*100)+'%</text>';
 for(const t of [0,10,20,30,40])svg+='<text x="'+X(t)+'" y="319" font-size="13" text-anchor="middle" fill="#536970">'+t+'</text>';
 svg+='<text x="355" y="342" font-size="14" text-anchor="middle" fill="#23343b">Time (model units)</text><text x="62" y="24" font-size="14" fill="#23343b">Product (% of reference equilibrium)</text>';
 for(const [key,color,dash] of [['ordinary','#3979b9',''],['feedback','#17695f','stroke-dasharray="8 4"']])svg+='<polyline points="'+rows.map(r=>X(r.t).toFixed(2)+','+Y(r[key]).toFixed(2)).join(' ')+'" fill="none" stroke="'+color+'" stroke-width="3" '+dash+'/>';
 plot.innerHTML=svg;
 const a=halfTime(b,0,x0),d=halfTime(b,c,x0),fmt=t=>t===null?'No startup':t>40?'Beyond graph':t.toFixed(2)+' units';
 $('ordinary-time').textContent=fmt(a);$('feedback-time').textContent=fmt(d);
 $('finding').textContent=c===0?'Feedback is off. Both systems behave identically.':active==='none'?'Neither starts: positive feedback cannot produce its first catalyst from nothing.':active==='seed'?'The seed enables feedback to operate. The ordinary reaction stays at its starting amount.':'Feedback accelerates the approach to the same equilibrium. It does not create a new equilibrium or energy source.';
}
strength.addEventListener('input',render);
document.querySelectorAll('[data-preset]').forEach(btn=>btn.addEventListener('click',()=>{active=btn.dataset.preset;render();}));
$('reset').addEventListener('click',()=>{active='basal';strength.value='1';render();});
$('csv').addEventListener('click',()=>{const {b,x0}=presets[active];const csv='time,ordinary,feedback,basal_rate,feedback_strength,initial_product\n'+rows.map(r=>[r.t,r.ordinary,r.feedback,b,strength.value,x0].join(',')).join('\n');const url=URL.createObjectURL(new Blob([csv],{type:'text/csv'}));const a=document.createElement('a');a.href=url;a.download='chemical-startup-'+active+'.csv';a.click();setTimeout(()=>URL.revokeObjectURL(url),1000);});
render();
