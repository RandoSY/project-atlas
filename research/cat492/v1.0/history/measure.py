from Bio.PDB import PDBParser,ShrakeRupley,NeighborSearch
from Bio.PDB.Selection import unfold_entities
from Bio.PDB.Structure import Structure
from Bio.PDB.Model import Model
import numpy as np
from scipy.spatial.distance import cdist
for pdb in ['1DGF','1DGB','1QQW','1F4J','3NWL']:
 m=PDBParser(QUIET=True).get_structure('',pdb)[0]
 i=491 if pdb=='3NWL' else 492
 atoms=[a for a in m.get_atoms() if a.parent.resname!='HOH' and a.parent.parent.id in 'ABCD' and a.element!='H']
 ns=NeighborSearch(atoms)
 for c in 'ABCD':
  h=m[c][i]; sc=[a for a in h if a.id not in ['N','CA','C','O']]
  def d(test,source=sc):
   dest=[a for a in atoms if test(a.parent,a)]
   if not dest:return '-'
   v=cdist([a.coord for a in source],[a.coord for a in dest]);u,j=np.unravel_index(v.argmin(),v.shape);a=dest[j];r=a.parent
   return f'{source[u].id}-{r.parent.id}{r.resname}{r.id[1]}.{a.id} {v.min():.2f}'
  st=Structure('');mo=Model(0);st.add(mo)
  from Bio.PDB.Chain import Chain
  for r in set(r for a in h for r in ns.search(a.coord,9,'R')):
   k=r.parent.id
   if k not in mo:mo.add(Chain(k))
   mo[k].add(r.copy())
  ShrakeRupley(n_points=500).compute(mo)
  print(pdb,c,h.resname,round(sum(mo[c][i][a.id].sasa for a in sc),1),d(lambda r,a:a.element=='FE'),d(lambda r,a:r.resname=='HEM'),d(lambda r,a:r.resname=='NDP'),d(lambda r,a:r.parent.id!=c),d(lambda r,a:r.parent.id==c and abs(r.id[1]-i)>1 and a.element in ['N','O'],[a for a in sc if a.element=='N']),flush=True)
  if c=='A' and pdb in ['1DGF','3NWL']:
   for r in ns.search(h['CG'].coord,10,'R'):
    if r!=h and min(a-b for a in sc for b in r)<5:print(d(lambda p,a:p==r))
