/* Explicit board contract and executable identity. */
(function(root){
'use strict';
function identity(program){let h=2166136261;for(const i of program){h=Math.imul(h^(i.word&255),16777619);h=Math.imul(h^(i.word>>>8),16777619);}return (h>>>0).toString(16).padStart(8,'0').toUpperCase()+'-'+program.length;}
function fromBasic(meta){const vars=new Map(meta.variables.map(v=>[v.name.toUpperCase(),v.address]));const state=vars.get('STATE'),score=vars.get('SCORE');return state===undefined||score===undefined?null:{state,score};}
const reference={state:19,score:17};
root.AtlasLiveProgram={identity,fromBasic,reference};
if(typeof module!=='undefined')module.exports=root.AtlasLiveProgram;
})(typeof globalThis!=='undefined'?globalThis:this);