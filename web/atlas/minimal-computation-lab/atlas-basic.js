/* Atlas BASIC 0.2: structured GC BASIC-inspired PIC10F200 compiler. */
(function(root){
'use strict';
function compileDetailed(src){
 const aliases=new Map(),lines=[];
 for(const [i,raw] of src.split(/\r?\n/).entries()){
  const pieces=raw.match(/"(?:[^"]|"")*"|[^"']+|'[^\n]*/g)||[];
  let s='';for(const p of pieces){if(p.startsWith("'"))break;s+=p.startsWith('"')?p:p.toUpperCase();}
  s=s.trim();if(!s)continue;
  const def=s.match(/^#DEFINE\s+([A-Z][A-Z0-9_]*)\s+(GPIO\.[0-3]|\d+|0X[0-9A-F]+|0B[01]+)$/);
  if(def){if(aliases.has(def[1]))throw Error('BASIC line '+(i+1)+': duplicate constant');aliases.set(def[1],def[2]);continue;}
  s=s.split(/("(?:[^"]|"")*")/).map((p,j)=>j%2?p:p.replace(/\b[A-Z][A-Z0-9_]*\b/g,w=>aliases.get(w)||w).replace(/\b(?:0X[0-9A-F]+|0B[01]+)\b/g,v=>String(Number(v.toLowerCase())))).join('');
  lines.push({s,n:i+1});
 }
 const vars=new Map(),code=[],dirs=new Map();let started=false,chip=false,serial=0,txUsed=false,gpioInit=null,txPin=0,txDeclared=false;
 const locations=[];let origin=0;
 const emit=(...v)=>{for(const s of v){code.push(s);locations.push(origin);}},err=(l,m)=>{throw Error('BASIC line '+l.n+': '+m)};
 function reg(v,l){if(!vars.has(v))err(l,'Unknown byte '+v);return vars.get(v);}
 function val(v,l){if(!/^\d+$/.test(v)||Number(v)>255)err(l,'Expected byte literal 0–255');return Number(v);}
 function init(){if(started)return;started=true;if(!chip)throw Error('Use #chip 10F200, 4');let mask=15;for(const [pin,out] of dirs)if(out)mask&=~(1<<pin);const previous=origin;origin=0;if(gpioInit===null)emit('MOVLW '+mask,'TRIS GPIO','CLRF GPIO');else{if(gpioInit&mask)throw Error('#gpioinit may only set output bits');emit('MOVLW '+gpioInit,'MOVWF GPIO','MOVLW '+mask,'TRIS GPIO');}origin=previous;}
 const block=[];let delayRegs=null;
 const fresh=()=> '__B_'+(++serial);
 function temp(l){if(vars.size>=16)err(l,'RAM exhausted (16 bytes)');const r=16+vars.size;vars.set('__TEMP_'+r,r);return r;}
 function top(l,kind){const b=block.at(-1);if(!b||b.kind!==kind)err(l,'Expected matching '+kind);return b;}
 function loadW(v,l){if(/^\d+$/.test(v))emit('MOVLW '+val(v,l));else emit('MOVF '+reg(v,l)+',W');}
 function cond(s,dest,l,want=true){
  const m=s.trim().match(/^(GPIO\.[0-3]|[A-Z][A-Z0-9_]*)\s*(<>|>=|<=|=|>|<)\s*(\d+|[A-Z][A-Z0-9_]*)$/);
  if(!m)err(l,'Expected a single comparison');let [,a,op,b]=m;
  if(!want)op=({'=':'<>','<>':'=','>':'<=','<':'>=','>=':'<','<=':'>'})[op];
  if(a.startsWith('GPIO.')){b=b==='ON'?'1':b==='OFF'?'0':b;if(!['=','<>'].includes(op)||!['0','1'].includes(b))err(l,'GPIO comparison needs = or <> 0/1');emit(((b==='1')===(op==='=')?'BTFSC':'BTFSS')+' GPIO,'+a.at(-1),'GOTO '+dest);return;}
  loadW(b,l);emit('SUBWF '+reg(a,l)+',W');
  if(op==='='||op==='<>')emit((op==='='?'BTFSC':'BTFSS')+' STATUS,2','GOTO '+dest);
  else if(op==='>='||op==='<')emit((op==='>='?'BTFSC':'BTFSS')+' STATUS,0','GOTO '+dest);
  else if(op==='<=')emit('BTFSS STATUS,0','GOTO '+dest,'BTFSC STATUS,2','GOTO '+dest);
  else{const skip=fresh();emit('BTFSS STATUS,0','GOTO '+skip,'BTFSS STATUS,2','GOTO '+dest,skip+':');}
 }
 function delay(n,unit,l){
  const us=n*(unit==='S'?1000000:unit==='MS'?1000:1);
  if(!Number.isSafeInteger(us)||us<0||us>65535000)err(l,'Delay must be 0–65.535 seconds');if(!us)return;
  if(!delayRegs)delayRegs=[temp(l),temp(l)];const [outer,inner]=delayRegs;
  let ms=Math.floor(us/1000),rest=us%1000;
  while(ms){const count=Math.min(255,ms),a=fresh(),b=fresh();emit('MOVLW '+count,'MOVWF '+outer,a+':','MOVLW 249','MOVWF '+inner,b+':','NOP','DECFSZ '+inner+',F','GOTO '+b,'DECFSZ '+outer+',F','GOTO '+a);ms-=count;}
  while(rest>=4){const k=Math.min(255,Math.floor((rest-1)/3)),b=fresh();emit('MOVLW '+k,'MOVWF '+inner,b+':','DECFSZ '+inner+',F','GOTO '+b);rest-=3*k+1;}
  for(let j=0;j<rest;j++)emit('NOP');
 }
 function output(pin,on,l){if(!dirs.get(+pin))err(l,'Requires output pin');emit((on?'BSF':'BCF')+' GPIO,'+pin);}
 function startTX(l){if(!dirs.get(txPin))err(l,'Serial output requires GP'+txPin+' output');txUsed=true;emit('BCF GPIO,'+txPin,'CALL __ATLAS_BIT','CALL __ATLAS_BIT');}
 const tx=n=>emit('MOVLW '+n,'CALL __ATLAS_TX');
 function decimal(v,l){const tag=fresh();loadW(v,l);emit('MOVWF 29','CLRF 30',tag+'_H:','MOVLW 100','SUBWF 29,W','BTFSS STATUS,0','GOTO '+tag+'_HD','MOVWF 29','INCF 30,F','GOTO '+tag+'_H',tag+'_HD:','MOVF 30,W','IORLW 48','CALL __ATLAS_TX','CLRF 30',tag+'_T:','MOVLW 10','SUBWF 29,W','BTFSS STATUS,0','GOTO '+tag+'_TD','MOVWF 29','INCF 30,F','GOTO '+tag+'_T',tag+'_TD:','MOVF 30,W','IORLW 48','CALL __ATLAS_TX','MOVF 29,W','IORLW 48','CALL __ATLAS_TX');}

 for(let i=0;i<lines.length;i++){
  const l=lines[i];origin=l.n;let s=l.s,m;
  if((m=s.match(/^#CHIP\s+10F200\s*,\s*4$/))){if(started||chip)err(l,'Chip declaration must appear once at top');chip=true;continue;}
  if((m=s.match(/^DIM\s+([A-Z][A-Z0-9_]*)\s+AS\s+BYTE$/))){if(started||vars.has(m[1])||vars.size>=16)err(l,'Declare up to 16 unique bytes at top');vars.set(m[1],16+vars.size);continue;}
  if((m=s.match(/^DIR\s+GPIO\.([0-3])\s+(IN|OUT)$/))){if(started||m[1]==='3'&&m[2]==='OUT')err(l,'Declare directions at top; GP3 is input-only');dirs.set(+m[1],m[2]==='OUT');continue;}
  if((m=s.match(/^#SERIALPIN\s+([0-2])$/))){if(started||txDeclared)err(l,'Declare #serialpin 0–2 once before executable code');txPin=Number(m[1]);txDeclared=true;continue;}
  if((m=s.match(/^#GPIOINIT\s+([0-7])$/))){if(started||gpioInit!==null)err(l,'Declare #gpioinit 0–7 once before executable code');gpioInit=Number(m[1]);continue;}
  init();
  if((m=s.match(/^([A-Z][A-Z0-9_]*):$/))){emit(m[1]+':');continue;}
  if(s==='DO'){const tag='__DO_'+(++serial);block.push({kind:'DO',tag,end:tag+'_END'});emit(tag+':');continue;}
  if((m=s.match(/^DO\s+(WHILE|UNTIL)\s+(.+)$/))){const tag=fresh();block.push({kind:'DO',tag,end:tag+'_END'});emit(tag+':');cond(m[2],tag+'_END',l,m[1]==='UNTIL');continue;}
  if((m=s.match(/^LOOP(?:\s+(WHILE|UNTIL)\s+(.+))?$/))){const b=top(l,'DO');block.pop();if(m[1])cond(m[2],b.tag,l,m[1]==='WHILE');else emit('GOTO '+b.tag);emit(b.end+':');continue;}
  if((m=s.match(/^IF\s+(.+)\s+THEN$/))){const tag=fresh();block.push({kind:'IF',tag,hasElse:false});cond(m[1],tag+'_ELSE',l,false);continue;}
  if(s==='ELSE'){const b=top(l,'IF');if(b.hasElse)err(l,'Duplicate ELSE');b.hasElse=true;emit('GOTO '+b.tag+'_END',b.tag+'_ELSE:');continue;}
  if(/^END\s*IF$/.test(s)){const b=top(l,'IF');block.pop();emit(b.tag+(b.hasElse?'_END:':'_ELSE:'));continue;}
  if((m=s.match(/^WHILE\s+(.+)$/))){const tag=fresh();block.push({kind:'WHILE',tag,end:tag+'_END'});emit(tag+':');cond(m[1],tag+'_END',l,false);continue;}
  if(/^(WEND|END WHILE)$/.test(s)){const b=top(l,'WHILE');block.pop();emit('GOTO '+b.tag,b.end+':');continue;}
  if((m=s.match(/^REPEAT\s+(\d+)$/))){const n=val(m[1],l),r=temp(l),tag=fresh();emit('MOVLW '+n,'MOVWF '+r);if(!n)emit('GOTO '+tag+'_END');emit(tag+':');block.push({kind:'REPEAT',r,tag,end:tag+'_END'});continue;}
  if(/^END\s*REPEAT$/.test(s)){const b=top(l,'REPEAT');block.pop();emit('DECFSZ '+b.r+',F','GOTO '+b.tag,b.end+':');continue;}
  if((m=s.match(/^FOR\s+([A-Z][A-Z0-9_]*)\s*=\s*(\d+)\s+TO\s+(\d+)(?:\s+STEP\s+(-?1))?$/))){const r=reg(m[1],l),start=val(m[2],l),limit=val(m[3],l),step=Number(m[4]||1),tag=fresh();emit('MOVLW '+start,'MOVWF '+r);if(step===1?start>limit:start<limit)emit('GOTO '+tag+'_END');emit(tag+':');block.push({kind:'FOR',name:m[1],r,limit,step,tag,end:tag+'_END'});continue;}
  if((m=s.match(/^NEXT(?:\s+([A-Z][A-Z0-9_]*))?$/))){const b=top(l,'FOR');if(m[1]&&m[1]!==b.name)err(l,'NEXT variable mismatch');block.pop();cond(b.name+(b.step===1?'>=':'<=')+b.limit,b.end,l);emit((b.step===1?'INCF':'DECF')+' '+b.r+',F','GOTO '+b.tag,b.end+':');continue;}
  if((m=s.match(/^EXIT\s+(DO|FOR|REPEAT|WHILE)$/))){const b=[...block].reverse().find(x=>x.kind===m[1]);if(!b)err(l,'EXIT outside loop');emit('GOTO '+b.end);continue;}
  if((m=s.match(/^WAIT\s+(WHILE|UNTIL)\s+(.+)$/))){const tag=fresh();emit(tag+':');cond(m[2],tag,l,m[1]==='WHILE');continue;}
  if((m=s.match(/^WAIT\s+(\d+)\s*(US|MS|S)$/))){delay(Number(m[1]),m[2],l);continue;}
  if((m=s.match(/^PULSEOUT\s+GPIO\.([0-2])\s*,\s*(\d+)\s*(US|MS|S)$/))){output(m[1],true,l);delay(Number(m[2]),m[3],l);output(m[1],false,l);continue;}
  if((m=s.match(/^TOGGLE\s+GPIO\.([0-2])$/))){if(!dirs.get(+m[1]))err(l,'TOGGLE requires output');emit('MOVLW '+(1<<m[1]),'XORWF GPIO,F');continue;}
  if(s==='END'||s==='STOP'){const tag=fresh();emit(tag+':','GOTO '+tag);continue;}
  if((m=s.match(/^PRINT(?:\s+(.+))?$/))){startTX(l);if(m[1]){for(const item of m[1].match(/"(?:[^"]|"")*"|[^,]+/g)||[]){const v=item.trim();if(!v)continue;if(/^"(?:[^"]|"")*"$/.test(v)){for(const ch of v.slice(1,-1).replace(/""/g,'"')){if(ch.charCodeAt(0)>127)err(l,'PRINT accepts ASCII only');tx(ch.charCodeAt(0));}}else decimal(v,l);}}tx(13);tx(10);continue;}
  if((m=s.match(/^(GOTO|GOSUB)\s+([A-Z][A-Z0-9_]*)$/))){emit((m[1]==='GOSUB'?'CALL':'GOTO')+' '+m[2]);continue;}
  if(s==='RETURN'){emit('RETLW 0');continue;}
  if((m=s.match(/^IF\s+GPIO\.([0-3])\s*=\s*([01])\s+THEN\s+GOTO\s+([A-Z][A-Z0-9_]*)$/))){emit((m[2]==='1'?'BTFSC':'BTFSS')+' GPIO,'+m[1],'GOTO '+m[3]);continue;}
  if((m=s.match(/^IF\s+([A-Z][A-Z0-9_]*)\s*(=|<>)\s*(\d+)\s+THEN\s+GOTO\s+([A-Z][A-Z0-9_]*)$/))){emit('MOVLW '+val(m[3],l),'SUBWF '+reg(m[1],l)+',W',(m[2]==='='?'BTFSC':'BTFSS')+' STATUS,2','GOTO '+m[4]);continue;}
  if((m=s.match(/^IF\s+(.+)\s+THEN\s+GOTO\s+([A-Z][A-Z0-9_]*)$/))){cond(m[1],m[2],l);continue;}
  if((m=s.match(/^([A-Z][A-Z0-9_]*)\s*=\s*GPIO\.([0-3])$/))){const r=reg(m[1],l);emit('CLRF '+r,'BTFSC GPIO,'+m[2],'INCF '+r+',F');continue;}
  if((m=s.match(/^SET\s+GPIO\.([0-2])\s+(ON|OFF)$/))){if(!dirs.get(+m[1]))err(l,'SET requires output pin');emit((m[2]==='ON'?'BSF':'BCF')+' GPIO,'+m[1]);continue;}
  if((m=s.match(/^GPIO\s*=\s*(\d+)$/))){const v=val(m[1],l);if(v>7)err(l,'GPIO output mask must be 0–7');if(v===0)emit('CLRF GPIO');else emit('MOVLW '+v,'MOVWF GPIO');continue;}
  if((m=s.match(/^([A-Z][A-Z0-9_]*)\s*=\s*(\d+)$/))){const r=reg(m[1],l),v=val(m[2],l);if(v===0)emit('CLRF '+r);else emit('MOVLW '+v,'MOVWF '+r);continue;}
  if((m=s.match(/^([A-Z][A-Z0-9_]*)\s*=\s*([A-Z][A-Z0-9_]*)\s+AND\s+(\d+)$/))){emit('MOVF '+reg(m[2],l)+',W','ANDLW '+val(m[3],l),'MOVWF '+reg(m[1],l));continue;}
  if((m=s.match(/^([A-Z][A-Z0-9_]*)\s*=\s*([A-Z][A-Z0-9_]*)\s*([+-])\s*(\d+)$/))&&m[1]===m[2]){
   const r=reg(m[1],l),v=val(m[4],l),next=lines[i+1]?.s||'';
   const d=next.match(/^IF\s+([A-Z][A-Z0-9_]*)\s*<>\s*0\s+THEN\s+GOTO\s+([A-Z][A-Z0-9_]*)$/);
   if(m[3]==='-'&&v===1&&d&&d[1]===m[1]){emit('DECFSZ '+r+',F');origin=lines[i+1].n;emit('GOTO '+d[2]);i++;continue;}
   if(v===1)emit((m[3]==='+'?'INCF':'DECF')+' '+r+',F');else emit('MOVLW '+v,(m[3]==='+'?'ADDWF':'SUBWF')+' '+r+',F');continue;
  }
  if((m=s.match(/^([A-Z][A-Z0-9_]*)\s*=\s*([A-Z][A-Z0-9_]*)$/))){emit('MOVF '+reg(m[2],l)+',W','MOVWF '+reg(m[1],l));continue;}

  if((m=s.match(/^SERIALREPORT\s+([A-Z][A-Z0-9_]*)\s*,\s*([A-Z][A-Z0-9_]*)$/))){
   if(!dirs.get(txPin))err(l,'SerialReport requires GP'+txPin+' output');if(vars.size>10)err(l,'SerialReport reserves RAM 0x1A–0x1F; declare at most 10 bytes');
   txUsed=true;const state=reg(m[1],l),score=reg(m[2],l),tag='__REP_'+(++serial);
   const send=n=>emit('MOVLW '+n,'CALL __ATLAS_TX');
   emit('BCF GPIO,'+txPin,'CALL __ATLAS_BIT','CALL __ATLAS_BIT');
   send(82);send(44);emit('MOVF '+state+',W','ANDLW 7','IORLW 48','CALL __ATLAS_TX');send(44);
   emit('MOVF '+score+',W','MOVWF 29','CLRF 30',tag+'_H:','MOVLW 100','SUBWF 29,W','BTFSS STATUS,0','GOTO '+tag+'_HD','MOVWF 29','INCF 30,F','GOTO '+tag+'_H',tag+'_HD:','MOVF 30,W','IORLW 48','CALL __ATLAS_TX','CLRF 30',tag+'_T:','MOVLW 10','SUBWF 29,W','BTFSS STATUS,0','GOTO '+tag+'_TD','MOVWF 29','INCF 30,F','GOTO '+tag+'_T',tag+'_TD:','MOVF 30,W','IORLW 48','CALL __ATLAS_TX','MOVF 29,W','IORLW 48','CALL __ATLAS_TX');
   send(48);send(13);send(10);continue;
  }
  if((m=s.match(/^([A-Z][A-Z0-9_]*)\s*=\s*NOT\s+([A-Z][A-Z0-9_]*)$/))){emit('COMF '+reg(m[2],l)+',W','MOVWF '+reg(m[1],l));continue;}
  if((m=s.match(/^([A-Z][A-Z0-9_]*)\s*=\s*([A-Z][A-Z0-9_]*)\s*(\+|-|AND|OR|XOR)\s*(\d+|[A-Z][A-Z0-9_]*)$/))){const [,d,a,op,b]=m;loadW(b,l);emit(({'+':'ADDWF','-':'SUBWF',AND:'ANDWF',OR:'IORWF',XOR:'XORWF'})[op]+' '+reg(a,l)+',W','MOVWF '+reg(d,l));continue;}
  err(l,'Unsupported statement: '+s);
 }
 origin=0;
 if(block.length)throw Error('Unclosed '+block.at(-1).kind+' block');if(txUsed&&vars.size>10)throw Error('Serial output reserves RAM 0x1A–0x1F; maximum 10 allocated bytes');if(code.at(-1)?.endsWith(':')){const tag=fresh();emit(tag+':','GOTO '+tag);}if(!started)throw Error('No executable BASIC statements');
 if(txUsed)emit('GOTO __ATLAS_TX_END','__ATLAS_TX:','MOVWF 26','MOVLW 8','MOVWF 27','BSF GPIO,'+txPin,'CALL __ATLAS_BIT','__ATLAS_TX_LOOP:','RRF 26,F','BTFSC STATUS,0','BCF GPIO,'+txPin,'BTFSS STATUS,0','BSF GPIO,'+txPin,'CALL __ATLAS_BIT','DECFSZ 27,F','GOTO __ATLAS_TX_LOOP','BCF GPIO,'+txPin,'CALL __ATLAS_BIT','RETLW 0','__ATLAS_BIT:','MOVLW 30','MOVWF 28','__ATLAS_BIT_LOOP:','DECFSZ 28,F','GOTO __ATLAS_BIT_LOOP','RETLW 0','__ATLAS_TX_END:','GOTO __ATLAS_TX_END');
 return {asm:'; Generated by Atlas BASIC — PIC10F200, 4 MHz\n'+ (txUsed&&txPin!==0?'; UART TX GP'+txPin+'\n':'')+code.join('\n'),source:src,txPin:txUsed?txPin:null,map:code.flatMap((s,i)=>s.endsWith(':')?[]:[locations[i]]),variables:[...vars].filter(([name])=>!name.startsWith('__TEMP_')).map(([name,address])=>({name,address})),temporaries:[...vars].filter(([name])=>name.startsWith('__TEMP_')).map(([name,address])=>({name,address}))};
}
function compileBasic(src){return compileDetailed(src).asm;}
root.compileAtlasBasic=compileBasic;root.compileAtlasBasicDetailed=compileDetailed;
if(typeof module!=='undefined')module.exports={compileAtlasBasic:compileBasic,compileAtlasBasicDetailed:compileDetailed};
})(typeof globalThis!=='undefined'?globalThis:this);
