"""Regular Python: standard library only, no NumPy or CUDA."""
import heapq, time
from common import parser,load,score,write_results

def rankings(a,b,top):
    counts=[x.bit_count() for x in b]
    for x in a:
        n=x.bit_count()
        best=heapq.nlargest(top,((score(x,y,n,counts[j]),-j) for j,y in enumerate(b)))
        yield [(s,-negj) for s,negj in best]

if __name__=='__main__':
    args=parser().parse_args(); e,h,a,b=load(args)
    start=time.perf_counter()
    write_results(args,e,h,rankings(a,b,args.top),'CPython',start)
