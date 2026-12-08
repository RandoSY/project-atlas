/* Atlas BASIC: a deliberately small GC BASIC-inspired PIC10F200 compiler. */
(function(root){
'use strict';
function compileBasic(src){
 const lines=src.split(/\r?\n/).map((x,i)=>({s:x.split("'")[0].trim().toUpperCase(),n:i+1})).filter(x=>x.s);
 const vars=new Map(),code=[],dirs=new Map();let started=false,chip=false,serial=0,txUsed=false;
 const emit=(...v)=>code.push(...v),err=(l,m)=>{throw Error('BASIC line '+l.n+': '+m)};
 function reg(v,l){if(!vars.has(v))err(l,'Unknown byte '+v);return vars.get(v);}
 function val(v,l){if(!/^\d+$/.test(v)||Number(v)>255)err(l,'Expected byte literal 0–255');return Number(v);}
 function init(){if(started)return;started=true;if(!chip)throw Error('Use #chip 10F200, 4');let mask=15;for(const [pin,out] of dirs)if(out)mask&=~(1<<pin);emit('MOVLW '+mask,'TRIS GPIO','CLRF GPIO');}
 const block=[];
 for(let i=0;i<lines.length;i++){
  const l=lines[i];let s=l.s,m;
  if((m=s.match(/^#CHIP\s+10F200\s*,\s*4$/))){if(started||chip)err(l,'Chip declaration must appear once at top');chip=true;continue;}
  if((m=s.match(/^DIM\s+([A-Z][A-Z0-9_]*)\s+AS\s+BYTE$/))){if(started||vars.has(m[1])||vars.size>=16)err(l,'Declare up to 16 unique bytes at top');vars.set(m[1],16+vars.size);continue;}
  if((m=s.match(/^DIR\s+GPIO\.([0-3])\s+(IN|OUT)$/))){if(started||m[1]==='3'&&m[2]==='OUT')err(l,'Declare directions at top; GP3 is input-only');dirs.set(+m[1],m[2]==='OUT');continue;}
  init();
  if((m=s.match(/^([A-Z][A-Z0-9_]*):$/))){emit(m[1]+':');continue;}
  if(s==='DO'){const tag='__DO_'+(++serial);block.push(tag);emit(tag+':');continue;}
  if(s==='LOOP'){if(!block.length)err(l,'LOOP without DO');emit('GOTO '+block.pop());continue;}
  if((m=s.match(/^(GOTO|GOSUB)\s+([A-Z][A-Z0-9_]*)$/))){emit((m[1]==='GOSUB'?'CALL':'GOTO')+' '+m[2]);continue;}
  if(s==='RETURN'){emit('RETLW 0');continue;}
  if((m=s.match(/^IF\s+GPIO\.([0-3])\s*=\s*([01])\s+THEN\s+GOTO\s+([A-Z][A-Z0-9_]*)$/))){emit((m[2]==='1'?'BTFSC':'BTFSS')+' GPIO,'+m[1],'GOTO '+m[3]);continue;}
  if((m=s.match(/^IF\s+([A-Z][A-Z0-9_]*)\s*(=|<>)\s*(\d+)\s+THEN\s+GOTO\s+([A-Z][A-Z0-9_]*)$/))){emit('MOVLW '+val(m[3],l),'SUBWF '+reg(m[1],l)+',W',(m[2]==='='?'BTFSC':'BTFSS')+' STATUS,2','GOTO '+m[4]);continue;}
  if((m=s.match(/^SET\s+GPIO\.([0-2])\s+(ON|OFF)$/))){if(!dirs.get(+m[1]))err(l,'SET requires output pin');emit((m[2]==='ON'?'BSF':'BCF')+' GPIO,'+m[1]);continue;}
  if((m=s.match(/^GPIO\s*=\s*(\d+)$/))){const v=val(m[1],l);if(v>7)err(l,'GPIO output mask must be 0–7');if(v===0)emit('CLRF GPIO');else emit('MOVLW '+v,'MOVWF GPIO');continue;}
  if((m=s.match(/^([A-Z][A-Z0-9_]*)\s*=\s*(\d+)$/))){const r=reg(m[1],l),v=val(m[2],l);if(v===0)emit('CLRF '+r);else emit('MOVLW '+v,'MOVWF '+r);continue;}
  if((m=s.match(/^([A-Z][A-Z0-9_]*)\s*=\s*([A-Z][A-Z0-9_]*)\s+AND\s+(\d+)$/))){emit('MOVF '+reg(m[2],l)+',W','ANDLW '+val(m[3],l),'MOVWF '+reg(m[1],l));continue;}
  if((m=s.match(/^([A-Z][A-Z0-9_]*)\s*=\s*([A-Z][A-Z0-9_]*)\s*([+-])\s*(\d+)$/))&&m[1]===m[2]){
   const r=reg(m[1],l),v=val(m[4],l),next=lines[i+1]?.s||'';
   const d=next.match(/^IF\s+([A-Z][A-Z0-9_]*)\s*<>\s*0\s+THEN\s+GOTO\s+([A-Z][A-Z0-9_]*)$/);
   if(m[3]==='-'&&v===1&&d&&d[1]===m[1]){emit('DECFSZ '+r+',F','GOTO '+d[2]);i++;continue;}
   if(v===1)emit((m[3]==='+'?'INCF':'DECF')+' '+r+',F');else emit('MOVLW '+v,(m[3]==='+'?'ADDWF':'SUBWF')+' '+r+',F');continue;
  }
  if((m=s.match(/^([A-Z][A-Z0-9_]*)\s*=\s*([A-Z][A-Z0-9_]*)$/))){emit('MOVF '+reg(m[2],l)+',W','MOVWF '+reg(m[1],l));continue;}

  if((m=s.match(/^SERIALREPORT\s+([A-Z][A-Z0-9_]*)\s*,\s*([A-Z][A-Z0-9_]*)$/))){
   if(!dirs.get(0))err(l,'SerialReport requires GP0 output');if(vars.size>10)err(l,'SerialReport reserves RAM 0x1A–0x1F; declare at most 10 bytes');
   txUsed=true;const state=reg(m[1],l),score=reg(m[2],l),tag='__REP_'+(++serial);
   const send=n=>emit('MOVLW '+n,'CALL __ATLAS_TX');
   emit('BCF GPIO,0','CALL __ATLAS_BIT','CALL __ATLAS_BIT');
   send(82);send(44);emit('MOVF '+state+',W','ANDLW 7','IORLW 48','CALL __ATLAS_TX');send(44);
   emit('MOVF '+score+',W','MOVWF 29','CLRF 30',tag+'_H:','MOVLW 100','SUBWF 29,W','BTFSS STATUS,0','GOTO '+tag+'_HD','MOVWF 29','INCF 30,F','GOTO '+tag+'_H',tag+'_HD:','MOVF 30,W','IORLW 48','CALL __ATLAS_TX','CLRF 30',tag+'_T:','MOVLW 10','SUBWF 29,W','BTFSS STATUS,0','GOTO '+tag+'_TD','MOVWF 29','INCF 30,F','GOTO '+tag+'_T',tag+'_TD:','MOVF 30,W','IORLW 48','CALL __ATLAS_TX','MOVF 29,W','IORLW 48','CALL __ATLAS_TX');
   send(48);send(13);send(10);continue;
  }
  err(l,'Unsupported statement: '+s);
 }
 if(block.length)throw Error('Unclosed DO block');if(!started)throw Error('No executable BASIC statements');
 if(txUsed)emit('GOTO __ATLAS_TX_END','__ATLAS_TX:','MOVWF 26','MOVLW 8','MOVWF 27','BSF GPIO,0','CALL __ATLAS_BIT','__ATLAS_TX_LOOP:','RRF 26,F','BTFSC STATUS,0','BCF GPIO,0','BTFSS STATUS,0','BSF GPIO,0','CALL __ATLAS_BIT','DECFSZ 27,F','GOTO __ATLAS_TX_LOOP','BCF GPIO,0','CALL __ATLAS_BIT','RETLW 0','__ATLAS_BIT:','MOVLW 30','MOVWF 28','__ATLAS_BIT_LOOP:','DECFSZ 28,F','GOTO __ATLAS_BIT_LOOP','RETLW 0','__ATLAS_TX_END:','GOTO __ATLAS_TX_END');
 return '; Generated by Atlas BASIC — PIC10F200, 4 MHz\n'+code.join('\n');
}
root.compileAtlasBasic=compileBasic;
if(typeof module!=='undefined')module.exports={compileAtlasBasic:compileBasic};
})(typeof globalThis!=='undefined'?globalThis:this);
