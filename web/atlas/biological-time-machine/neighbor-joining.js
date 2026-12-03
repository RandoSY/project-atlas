/* Atlas v0.2: descriptive neighbor joining, no clock or bootstrap. */
(function(root){
"use strict";
function buildTree(names, distances){
  const n=names.length;
  if(n<2 || distances.length!==n || distances.some(r=>r.length!==n)) throw Error("Need at least two sequences and a square matrix");
  for(let i=0;i<n;i++)for(let j=0;j<n;j++)if(!Number.isFinite(distances[i][j])||distances[i][j]<0||Math.abs(distances[i][j]-distances[j][i])>1e-10||(i===j&&distances[i][j]!==0))throw Error("Missing or invalid pair distance");
  let nodes=names.map(name=>({name,children:[]})), d=distances.map(r=>r.slice());
  while(nodes.length>2){
    const k=nodes.length, sums=d.map(r=>r.reduce((a,b)=>a+b,0));
    let a=0,b=1,best=Infinity;
    for(let i=0;i<k;i++)for(let j=i+1;j<k;j++){
      const q=(k-2)*d[i][j]-sums[i]-sums[j];
      if(q<best-1e-12){best=q;a=i;b=j;}
    }
    const da=.5*d[a][b]+(sums[a]-sums[b])/(2*(k-2)), db=d[a][b]-da;
    const parent={children:[{node:nodes[a],length:da},{node:nodes[b],length:db}]};
    const keep=nodes.map((_,i)=>i).filter(i=>i!==a&&i!==b);
    const next=keep.map(i=>keep.map(j=>d[i][j]));
    const edge=keep.map(i=>(d[i][a]+d[i][b]-d[a][b])/2);
    next.forEach((r,i)=>r.push(edge[i]));next.push([...edge,0]);
    nodes=[...keep.map(i=>nodes[i]),parent];d=next;
  }
  return {children:[{node:nodes[0],length:d[0][1]/2},{node:nodes[1],length:d[0][1]/2}]};
}
function newick(node){
  function visit(x){if(!x.children.length)return "'"+x.name.replace(/'/g,"''")+"'";
    return "("+x.children.map(e=>visit(e.node)+":"+e.length.toFixed(10)).join(",")+")";}
  return visit(node)+";";
}
function topologySvg(tree,displayName){
  const ns="http://www.w3.org/2000/svg", create=(tag,attrs={})=>{let e=document.createElementNS(ns,tag);for(let [k,v] of Object.entries(attrs))e.setAttribute(k,String(v));return e;};
  const svg=create("svg",{role:"img","aria-label":"Live unrooted neighbor-joining topology drawn with an arbitrary root"});const items=[];
  let tips=0,depth=0,negative=0;
  function walk(node,level){depth=Math.max(depth,level);const kids=node.children.map(e=>{if(e.length< -1e-10)negative++;return walk(e.node,level+1);});
    const item={node,level,kids,y:kids.length?kids.reduce((a,b)=>a+b.y,0)/kids.length:32+tips++*25};items.push(item);return item;}
  walk(tree,0);
  const width=800,height=Math.max(100,tips*25+40), step=510/Math.max(1,depth);
  svg.setAttribute("viewBox","0 0 "+width+" "+height);svg.setAttribute("width",width);svg.style.minWidth="650px";
  const x=item=>24+item.level*step;
  for(const item of items){
    for(const child of item.kids)svg.append(create("path",{d:"M"+x(item)+" "+item.y+" V"+child.y+" H"+x(child),fill:"none",stroke:"#327f79","stroke-width":1.8}));
    if(!item.kids.length){const t=create("text",{x:x(item)+7,y:item.y+4,fill:"#193d45","font-size":13,"data-tip":item.node.name});t.textContent=displayName(item.node.name);svg.append(t);}
  }
  return {svg,negative,tips};
}
root.AtlasNJ={buildTree,newick,topologySvg};
})(typeof globalThis!=="undefined"?globalThis:this);
