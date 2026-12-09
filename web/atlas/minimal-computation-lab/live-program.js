/* Explicit board contract and executable identity. */
(function(root){
'use strict';
function identity(program){let h=2166136261;for(const i of program){h=Math.imul(h^(i.word&255),16777619);h=Math.imul(h^(i.word>>>8),16777619);}return (h>>>0).toString(16).padStart(8,'0').toUpperCase()+'-'+program.length;}
function fromBasic(meta){const vars=new Map(meta.variables.map(v=>[v.name.toUpperCase(),v.address]));const state=vars.get('STATE'),score=vars.get('SCORE');return state===undefined||score===undefined||meta.txPin!==1?null:{state,score,board:'reaction-v2'};}
const reference={state:19,score:17,board:'reaction-v2'};
function circuitContext({game=false,loaded=null,draft=false,pending=false}={}){const actual=loaded?.board==='reaction-v2';const preview=(!actual&&(game||draft))||(pending&&draft);return {reaction:actual||game||draft,live:actual&&!preview,preview};}
function serialPin(asm,meta,contract){if(contract?.board==='reaction-v2')return 1;if(meta?.txPin!==null&&meta?.txPin!==undefined)return meta.txPin;const match=String(asm).match(/^; UART TX GP([0-2])\s*$/m);return match?Number(match[1]):0;}
root.AtlasLiveProgram={identity,fromBasic,reference,serialPin,circuitContext};
if(typeof module!=='undefined')module.exports=root.AtlasLiveProgram;
})(typeof globalThis!=='undefined'?globalThis:this);