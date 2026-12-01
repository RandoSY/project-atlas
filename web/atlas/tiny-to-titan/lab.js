"use strict";
const $=id=>document.getElementById(id);
function generate(rule,seed){
 let a=Array.from({length:65},(_,i)=>seed==="alternating"?i%2:Number(i===32));
 const rows=[a];
 for(let t=0;t<31;t++){a=a.map((c,i)=>(rule>>(((a[i-1]||0)<<2)|(c<<1)|(a[i+1]||0)))&1);rows.push(a)}
 return rows;
}
const lines=rows=>rows.map(r=>r.map(c=>c?"#":".").join(""));
let current;
function draw(){
 const rule=Number($("rule").value);current=generate(rule,$("seed").value);
 const canvas=$("pattern"),ctx=canvas.getContext("2d");
 ctx.fillStyle="#f0ece2";ctx.fillRect(0,0,650,320);ctx.fillStyle="#173d45";
 current.forEach((r,y)=>r.forEach((v,x)=>{if(v)ctx.fillRect(x*10,y*10,10,10)}));
 $("pattern-stats").textContent="Rule "+rule+" · "+current[31].reduce((a,b)=>a+b,0)+" active cells in final row · 2,015 cell updates";
 $("truth").replaceChildren();
 for(let i=7;i>=0;i--){const item=document.createElement("span");item.textContent=i.toString(2).padStart(3,"0")+" → "+((rule>>i)&1);$("truth").append(item)}
}
$("rule").addEventListener("change",draw);$("seed").addEventListener("change",draw);
$("reset").addEventListener("click",()=>{$("rule").value="30";$("seed").value="single";draw()});
$("export").addEventListener("click",()=>{const a=document.createElement("a"),url=URL.createObjectURL(new Blob([lines(current).join("\n")+"\n"],{type:"text/plain"}));a.href=url;a.download="rule-"+$("rule").value+"-browser-model.txt";a.click();setTimeout(()=>URL.revokeObjectURL(url),1000)});
$("verify").addEventListener("click",()=>{
 const actual=$("capture").value.trim().split(/\r?\n/),expected=lines(generate(30,"single"));
 if(actual.length!==32||actual.some(r=>!(/^[.#]{65}$/).test(r))){$("verify-result").textContent="Invalid capture: expected 32 rows of exactly 65 dots or hashes.";return}
 let mismatch=0;for(let i=0;i<32;i++)for(let j=0;j<65;j++)mismatch+=Number(actual[i][j]!==expected[i][j]);
 $("verify-result").textContent=mismatch?"FAIL: "+mismatch+" of 2,080 displayed cells differ.":"PASS: all 2,080 displayed cells match the reference.";
});
const tabs=[...document.querySelectorAll("[data-tab]")];
function select(tab,focus=false){tabs.forEach(b=>{const active=b===tab;b.setAttribute("aria-selected",String(active));b.tabIndex=active?0:-1;$(b.dataset.tab).hidden=!active});if(focus)tab.focus()}
tabs.forEach((tab,i)=>{tab.addEventListener("click",()=>select(tab));tab.addEventListener("keydown",e=>{let j;if(e.key==="ArrowRight")j=(i+1)%tabs.length;else if(e.key==="ArrowLeft")j=(i+tabs.length-1)%tabs.length;else if(e.key==="Home")j=0;else if(e.key==="End")j=tabs.length-1;else return;e.preventDefault();select(tabs[j],true)})});
select(tabs[0]);draw();
