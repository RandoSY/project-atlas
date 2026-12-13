"""ATLAS CAT | Python 3, standard library only."""
import csv, json, itertools, textwrap
from pathlib import Path
base = Path(__file__).resolve().parent
refs = json.loads((base/'references.json').read_text())
code = dict(zip(map(''.join,itertools.product("TCAG",repeat=3)),
    "FFLLSSSSYY**CC*WLLLLPPPPHHQQRRRRIIIMTTTTNNKKSSRRVVVVAAAADDEEGGGG"))
for ref in refs:
    dna = ref['dna']
    assert len(dna)==1584 and len(ref['s'])==527
    assert ''.join(code[dna[i:i+3]] for i in range(0,1584,3))==ref['s']+'*'
# Root the unweighted tree at the node of interest for Sankoff scoring.
tree = (0,(1,2),(3,(4,5)))
def costs(column,alphabet):
    def visit(node):
        if isinstance(node,int):
            return {a:0 if column[node]==a else 100 for a in alphabet}
        children = [visit(n) for n in node]
        return {a:sum(min(c[a],1+min(c.values())) for c in children) for a in alphabet}
    return visit(tree)
def optimal(scores):
    return ''.join(a for a,v in scores.items() if v==min(scores.values()))
seq = ''
with (base/'sites.csv').open('w',newline='') as f:
    writer=csv.writer(f)
    writer.writerow(['Position']+[r['name'] for r in refs]+['Ancestor','Minimum tree changes','Human codon','Chimp codon','Bonobo codon','Gorilla codon','Orangutan codon','Rhesus codon','DNA ancestor by base'])
    for i,col in enumerate(zip(*(r['s'] for r in refs))):
        scores=costs(col,'ACDEFGHIKLMNPQRSTVWY')
        aa=optimal(scores)
        seq+=aa if len(aa)==1 else 'X'
        codons=[r['dna'][3*i:3*i+3] for r in refs]
        bases=[optimal(costs(b,'ACGT')) for b in zip(*codons)]
        row=[i+1,*col,aa,min(scores.values()),*codons,''.join(b if len(b)==1 else '['+b+']' for b in bases)]
        writer.writerow(row)
        if col[0]!=col[1] or len(aa)>1: print(row)
for field in ('s','dna'):
    print(field,'human vs chimp differences',sum(x!=y for x,y in zip(refs[0][field],refs[1][field])))
print('Unique',527-seq.count('X'))
(base/'ancestor.fasta').write_text('>Human_Pan_CAT unweighted_parsimony X=unresolved\n'+textwrap.fill(seq,60)+'\n')
