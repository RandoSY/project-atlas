"""CUDA Python: one GPU thread per bacterial-human protein pair."""
import time
import numpy as np
from numba import cuda
from common import parser,load,write_results,WORDS,SCALE

@cuda.jit
def compare(a,b,na,nb,out,offset):
    p=cuda.grid(1)
    nh=b.shape[1]
    if p>=out.size: return
    i=p//nh; j=p%nh
    shared=0
    for w in range(WORDS):
        shared+=cuda.popc(a[offset+i,w]&b[w,j])
    union=na[offset+i]+nb[j]-shared
    out[i,j]=SCALE*shared//union if union else 0

def packed(masks):
    return np.frombuffer(b''.join(x.to_bytes(WORDS*4,'little') for x in masks),dtype='<u4').reshape(len(masks),WORDS).copy()

def rankings(a,b,top,batch):
    da=cuda.to_device(packed(a))
    db=cuda.to_device(np.ascontiguousarray(packed(b).T))
    na=cuda.to_device(np.array([x.bit_count() for x in a],dtype=np.int32))
    nb=cuda.to_device(np.array([x.bit_count() for x in b],dtype=np.int32))
    for offset in range(0,len(a),batch):
        rows=min(batch,len(a)-offset)
        out=cuda.device_array((rows,len(b)),dtype=np.int32)
        compare[(rows*len(b)+127)//128,128](da,db,na,nb,out,offset)
        values=out.copy_to_host()
        for row in values:
            # Stable ordering breaks equal scores by ascending FASTA index.
            best=np.argsort(-row,kind='stable')[:top]
            yield [(int(row[j]),int(j)) for j in best]

if __name__=='__main__':
    p=parser(); p.add_argument('--batch',type=int,default=16); args=p.parse_args()
    if args.batch<1: p.error('--batch must be positive')
    if not cuda.is_available(): raise SystemExit('CUDA unavailable: check driver and toolkit.')
    e,h,a,b=load(args); start=time.perf_counter()
    write_results(args,e,h,rankings(a,b,args.top,args.batch),'CUDA',start)
