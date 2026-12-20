"""Train the ATLAS two-token predictor on CPU or CUDA using PyTorch."""
import argparse
def cpu():
    import json, math
    rows=[format(i,'03b') for i in range(8)]
    vocab=['ROW',*rows,'LED','ON','OFF','.']
    data=[['ROW',x,'LED','ON' if x=='000' else 'OFF','.'] for x in rows]
    pairs=[(' '.join(line[i-2:i]),vocab.index(line[i])) for line in data for i in range(2,5)]
    w={k:[0.]*len(vocab) for k,_ in pairs}
    def prob(k):
        a=[math.exp(x-max(w[k])) for x in w[k]]
        return [x/sum(a) for x in a]
    def loss(examples):
        return -sum(math.log(prob(k)[y]) for k,y in examples)/len(examples)
    for t in range(61):
        if t%20==0: print(t,loss(pairs[:21]),loss(pairs[21:]))
        if t==60: break
        updated={k:a[:] for k,a in w.items()}
        for k,y in pairs[:21]:
            for j,p in enumerate(prob(k)):
                updated[k][j]+=(j==y)-p
        w=updated
    for x in rows:
        line=['ROW',x]
        for _ in range(3):
            p=prob(' '.join(line[-2:]))
            if p.count(max(p))>1:
                line.append('[unseen]')
                break
            line.append(vocab[p.index(max(p))])
        print(*line)
    with open('atlas-model.json','w',encoding='utf-8') as f:
        json.dump(dict(vocab=vocab,scores=w),f,indent=2)



def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--device',choices=['cpu','cuda'],default='cpu')
    args = parser.parse_args()
    device=args.device
    if device=="cpu": return cpu()
    import torch
    from torch.nn.functional import cross_entropy
    if device=='cuda':
        if not torch.cuda.is_available():
            raise SystemExit('CUDA unavailable. Use --device cpu.')
        print(torch.cuda.get_device_name(), torch.cuda.get_device_capability())
    rows=[format(i,'03b') for i in range(8)]
    vocab=['ROW',*rows,'LED','ON','OFF','.']
    data=[['ROW',x,'LED','ON' if x=='000' else 'OFF','.'] for x in rows]
    # One vector of trainable next-token scores per observed context.
    samples=[(tuple(line[i-2:i]),vocab.index(line[i])) for line in data for i in range(2,5)]
    contexts=sorted(set(c for c,_ in samples))
    def batch(subset):
        return (torch.tensor([contexts.index(c) for c,y in subset],device=device),
                torch.tensor([y for c,y in subset],device=device))
    x,y=batch(samples[:-3])
    u,v=batch(samples[-3:])
    w=torch.zeros(len(contexts),len(vocab),device=device,requires_grad=True)
    for t in range(61):
        loss=cross_entropy(w[x],y)
        if t in [0,20,60]:
            print(t,'train nats',loss.item(),'held-out nats',cross_entropy(w[u],v).item())
        if t<60:
            loss.backward()
            with torch.no_grad():
                w-=len(x)*w.grad
                w.grad.zero_()
    for row in rows:
        line=['ROW',row]
        for _ in range(3):
            scores=w[contexts.index(tuple(line[-2:]))]
            if scores.max()==scores.min():
                line.append('[unseen]')
                break
            line.append(vocab[int(scores.argmax())])
            if line[-1]=='.': break
        print(*line)
    torch.save(dict(scores=w.detach().cpu(),vocab=vocab,contexts=contexts),'atlas-model.pt')
if __name__=='__main__':
    main()
