"""Independent BLASTP reference search; requires NCBI BLAST+ on PATH."""
import argparse, csv, shutil, subprocess, tempfile
from pathlib import Path
from common import read_fasta,accession,gene

def main():
    p=argparse.ArgumentParser(); p.add_argument('--ecoli',default='ecoli.fasta.gz'); p.add_argument('--human',default='human.fasta.gz'); p.add_argument('--limit',type=int,default=0); p.add_argument('--threads',type=int,default=4); p.add_argument('--candidates',help='Optional CPU or GPU candidate CSV for recall analysis'); p.add_argument('--out',default='conserved_candidates.csv'); a=p.parse_args()
    if not all(shutil.which(x) for x in ('blastp','makeblastdb')): p.error('Install NCBI BLAST+ and put its bin directory on PATH.')
    if a.limit<0 or a.threads<1: p.error('Invalid limit or thread count')
    e=read_fasta(a.ecoli); h=read_fasta(a.human)
    if a.limit: e=e[:a.limit]
    screened=set()
    if a.candidates:
        with open(a.candidates,encoding='utf-8',newline='') as f:
            screened={(r['ecoli_accession'],r['human_accession']) for r in csv.DictReader(f)}
    accepted=found=0; unique=set(); unique_found=set()
    with tempfile.TemporaryDirectory() as tmp:
        d=Path(tmp)
        for prefix,records in [('ec',e),('hu',h)]:
            with (d/(prefix+'.fa')).open('w') as f:
                for i,(_,seq) in enumerate(records): f.write(f'>{prefix}_{i}\n{seq}\n')
        db=str(d/'human_db'); raw=d/'hits.tsv'
        subprocess.run(['makeblastdb','-in',str(d/'hu.fa'),'-dbtype','prot','-parse_seqids','-out',db],check=True)
        fields='qseqid sseqid pident qlen slen qstart qend sstart send evalue bitscore'
        subprocess.run(['blastp','-query',str(d/'ec.fa'),'-db',db,'-evalue','1e-5','-seg','yes','-max_hsps','1','-max_target_seqs',str(len(h)),'-num_threads',str(a.threads),'-outfmt','6 '+fields,'-out',str(raw)],check=True)
        with raw.open() as f,open(a.out,'w',newline='',encoding='utf-8') as output:
            w=csv.writer(output); w.writerow(['ecoli_accession','ecoli_gene','human_accession','human_gene','identity_pct','ecoli_coverage_pct','human_coverage_pct','evalue','bitscore','in_kmer_top','ecoli_description','human_description'])
            for line in f:
                q,s,ident,ql,sl,qs,qe,ss,se,ev,bs=line.split()
                qc=100*(int(qe)-int(qs)+1)/int(ql); sc=100*(int(se)-int(ss)+1)/int(sl)
                if float(ident)<25 or qc<50 or sc<50 or float(ev)>1e-5: continue
                eh=e[int(q.rsplit('_',1)[1])][0]; hh=h[int(s.rsplit('_',1)[1])][0]
                pair=(accession(eh),accession(hh)); hit=pair in screened
                accepted+=1; unique.add(pair[0])
                if hit: found+=1; unique_found.add(pair[0])
                w.writerow([pair[0],gene(eh),pair[1],gene(hh),ident,round(qc,2),round(sc,2),ev,bs,int(hit) if a.candidates else '',eh,hh])
    print(f'BLAST candidate pairs: {accepted}; bacterial proteins with hits: {len(unique)}/{len(e)} ({100*len(unique)/len(e):.2f}%)')
    if a.candidates: print(f'k-mer recall of accepted BLAST pairs: {found}/{accepted}; bacterial proteins recovered: {len(unique_found)}/{len(unique)}')

if __name__=='__main__': main()
