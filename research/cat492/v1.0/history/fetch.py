import struct,gzip,glob,subprocess,concurrent.futures,json
t=json.load(open('ref.json'))['ncbiRefSeq'][0]
coords=[n+1 for i,j in zip(*(map(int,t[k].strip(',').split(',')) for k in ('exonStarts','exonEnds'))) for n in range(max(i,t['cdsStart']),min(j,t['cdsEnd']))]
pos=coords[1474]
print(len(coords),coords[1473:1476])
def fetch(path):
 s=path[:-4]
 b=gzip.open(path).read()
 off=36+struct.unpack_from('<i',b,32)[0]
 nb,=struct.unpack_from('<i',b,off);off+=4
 for i in range(nb):
  key,count=struct.unpack_from('<Ii',b,off);off+=8+16*count
 loc=off+4+8*((pos-1)>>14)
 a,z=[x>>16 for x in struct.unpack_from('<QQ',b,loc)]
 print(s,a,z,flush=True)
 url=f'https://cdna.eva.mpg.de/neandertal/Vindija/VCF/{s}/chr11_mq25_mapab100.vcf.gz'
 subprocess.run(['curl','-sSL','-D',s+'.hdr','--max-filesize','3000000','--range',f'{a}-{z+65535}',url,'-o',s+'.gz'])
with concurrent.futures.ThreadPoolExecutor(3) as e:list(e.map(fetch,glob.glob('*.tbi')))
