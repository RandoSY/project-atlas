from Bio.PDB import PDBParser,Superimposer
import numpy as np
p=PDBParser(QUIET=True)
a,b=[p.get_structure('',i)[0] for i in ('1DGF','3NWL')]
sup=Superimposer()
sup.set_atoms(*[[m['A'][i-k]['CA'] for i in range(486,502)] for k,m in enumerate([a,b])])
print(sup.rms)
sup.apply(list(b.get_atoms()))
for m in a,b:
 for c in 'ABCD':
  k=int(m is b)
  print(c,[round(min(x-y for x in m[c][492-k] if x.element=='N' and x.id!='N' for y in m[c][j-k] if y.id.startswith(('OE','OD'))),2) for j in [453,488]])
from Bio.PDB import PDBIO
io=PDBIO();io.set_structure(b['A']);io.save('cow')
