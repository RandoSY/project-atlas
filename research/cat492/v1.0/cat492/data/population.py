import gzip,struct,subprocess,concurrent.futures,zlib
def query(k):
 base=f'https://gnomad-public-us-east-1.s3.amazonaws.com/release/4.1/vcf/{k}/gnomad.{k}.v4.1.sites.chr11.vcf.bgz'
 path=k+'.tbi'
 import os
 if not os.path.isfile(path):subprocess.run(['curl','-fLsS',base+'.tbi','-o',path],check=True)
 b=gzip.open(path).read()
 off=36+struct.unpack_from('<i',b,32)[0]
 nb,=struct.unpack_from('<i',b,off);off+=4
 for i in range(nb):
  key,count=struct.unpack_from('<Ii',b,off);off+=8+16*count
 loc=off+4+8*((34470998-1)>>14)
 a,z=[x>>16 for x in struct.unpack_from('<QQ',b,loc)]
 print(k,a,z,flush=True)
 data=subprocess.check_output(['curl','-fsSL','--range',f'{a}-{z+250000}',base])
 raw=b''
 while len(data)>=18:
  size=int.from_bytes(data[16:18],'little')+1
  if len(data)<size:break
  raw+=gzip.decompress(data[:size]);data=data[size:]
 lines=[r.split('\t') for r in raw.decode().splitlines() if r.startswith('chr11\t')]
 assert int(lines[0][1])<34470998<int(lines[-1][1])
 with open(k+'.tsv','w') as f:
  print('chrom','pos','id','ref','alt','filter','AC','AN','AF',sep='\t',file=f)
  for r in lines:
   if abs(int(r[1])-34470998)>25:continue
   d=dict(x.split('=',1) for x in r[7].split(';') if '=' in x)
   print(*r[:5],r[6],*[d.get(x,'.') for x in ['AC','AN','AF']],sep='\t',file=f)
with concurrent.futures.ThreadPoolExecutor(2) as pool:list(pool.map(query,['exomes','genomes']))
