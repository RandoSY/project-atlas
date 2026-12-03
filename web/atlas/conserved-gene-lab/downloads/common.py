"""Shared data loading and deterministic 3-mer similarity scoring."""
import argparse, csv, gzip, hashlib, heapq, json, re, time
from pathlib import Path
from urllib.request import urlopen

ROOT = 'https://ftp.ebi.ac.uk/pub/databases/reference_proteomes/QfO/'
URLS = {'ecoli': ROOT+'Bacteria/UP000000625_83333.fasta.gz',
        'human': ROOT+'Eukaryota/UP000005640_9606.fasta.gz'}
AA = {a:i for i,a in enumerate('ACDEFGHIKLMNPQRSTVWY')}
WORDS = 250   # 20**3 bits / 32
SCALE = 100000  # integer Jaccard, avoiding float disagreements or overflow

def read_fasta(path):
    opener = gzip.open if str(path).endswith('.gz') else open
    records=[]
    with opener(path, 'rt', encoding='utf-8') as f:
        header=None; seq=[]
        for line in f:
            line=line.strip()
            if line.startswith('>'):
                if header is not None: records.append((header,''.join(seq).upper()))
                header=line[1:]; seq=[]
            elif line: seq.append(line)
        if header is not None: records.append((header,''.join(seq).upper()))
    if not records or any(not s for _,s in records): raise ValueError(f'Invalid FASTA: {path}')
    return records

def accession(header):
    token=header.split()[0]; fields=token.split('|')
    return fields[1] if len(fields)>=3 else token

def gene(header):
    m=re.search(r'(?:^| )GN=(\S+)',header)
    return m.group(1) if m else ''

def mask(sequence):
    bits=0; code=0; n=0
    for a in sequence:
        if a not in AA: code=0; n=0; continue
        code=(code*20+AA[a])%8000; n+=1
        if n>=3: bits |= 1<<code
    return bits

def score(a,b,na=None,nb=None):
    shared=(a&b).bit_count()
    union=(a.bit_count() if na is None else na)+(b.bit_count() if nb is None else nb)-shared
    return SCALE*shared//union if union else 0

def download():
    for name,url in URLS.items():
        dest=Path(name+'.fasta.gz')
        if not dest.exists():
            tmp=dest.with_suffix('.part')
            with urlopen(url,timeout=120) as src, tmp.open('wb') as dst:
                while chunk:=src.read(1024*1024): dst.write(chunk)
            # Read the compressed file to verify its integrity before renaming.
            with gzip.open(tmp,'rb') as f:
                while f.read(1024*1024): pass
            tmp.replace(dest)
        print(name,len(read_fasta(dest)),hashlib.sha256(dest.read_bytes()).hexdigest(),flush=True)

def parser():
    p=argparse.ArgumentParser()
    p.add_argument('--ecoli',default='ecoli.fasta.gz'); p.add_argument('--human',default='human.fasta.gz')
    p.add_argument('--limit',type=int,default=0,help='First N bacterial proteins; 0=all')
    p.add_argument('--top',type=int,default=20); p.add_argument('--out',required=True)
    return p

def load(args):
    if args.limit<0 or args.top<1: raise ValueError('Use limit >= 0 and top >= 1')
    e=read_fasta(args.ecoli); h=read_fasta(args.human)
    if args.limit: e=e[:args.limit]
    return e,h,[mask(s) for _,s in e],[mask(s) for _,s in h]

FIELDS=['ecoli_accession','ecoli_gene','human_accession','human_gene','rank','jaccard_scaled','ecoli_description','human_description']

def write_results(args,e,h,rankings,backend,start):
    with open(args.out,'w',newline='',encoding='utf-8') as f:
        writer=csv.writer(f); writer.writerow(FIELDS)
        for i, ranked in enumerate(rankings):
            eh=e[i][0]
            for rank,(s,j) in enumerate(ranked,1):
                hh=h[j][0]
                writer.writerow([accession(eh),gene(eh),accession(hh),gene(hh),rank,s,eh,hh])
    elapsed=time.perf_counter()-start
    report={'backend':backend,'ecoli_proteins':len(e),'human_proteins':len(h),'pairs':len(e)*len(h),'top':args.top,'seconds':elapsed,'ecoli_sha256':hashlib.sha256(Path(args.ecoli).read_bytes()).hexdigest(),'human_sha256':hashlib.sha256(Path(args.human).read_bytes()).hexdigest()}
    Path(args.out+'.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report,indent=2))

if __name__=='__main__': download()
