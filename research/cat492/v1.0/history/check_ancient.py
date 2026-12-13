import gzip, csv, zlib
from pathlib import Path
def blocks(data):
 while len(data)>18:
  n=int.from_bytes(data[16:18],'little')+1
  if n>len(data):break
  yield gzip.decompress(data[:n])
  data=data[n:]
path=Path(__file__).resolve().parent
rows=list(csv.DictReader((path.parent/'cat492/data/ATLAS-CAT492-evidence.csv').open()))
assert len(rows)==9
for r in rows:
 data=b''.join(blocks((path/(r['Individual']+'.gz')).read_bytes())).decode()
 a=next(l.split() for l in data.splitlines() if l.startswith('11\t'+r['GRCh37_chr11_1based']+'\t'))
 d=dict(zip(a[8].split(':'),a[9].split(':')))
 assert d['GT']==r['Genotype']=='0/0' and d['GQ']==r['GQ'] and d['DP']==r['Depth'] and a[3]==r['Reference']
 assert all(sum(map(int,d[b].split(',')))==int(r[b+'_reads']) for b in 'ACGT')
print('9 calls confirmed.')
with gzip.open(path/'hg19.gz','rt') as f:
 hit=next(l for l in f if l.split()[:4]==['848','chr11','34492544','34492545'])
 assert '0G>5A(CGC>CAC)' in hit
 print(hit)
