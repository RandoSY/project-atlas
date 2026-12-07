#!/usr/bin/env python3
"""Project Atlas v0.6: CPU starter, standard library only.
A learned logistic neuron and a count-based character bigram.
Neither exercise is a transformer or proof of general intelligence.
The bundled corpus is original instructional text.
"""
import argparse
import hashlib
import json
import math
import random
from collections import Counter

TRAIN = (
    "light guides a small robot. dark gives a small robot shade. "
    "a sensor reads light. a controller uses a sensor. "
    "a robot moves toward light. a robot moves toward shade. "
    "a learner tests a prediction. a learner records evidence. "
)
TEST = "a small robot reads light. a learner tests evidence."

def sigmoid(x):
    return 1.0 / (1.0 + math.exp(-max(-60.0, min(60.0, x))))

def neuron(steps=1500, rate=0.8):
    data = [(0, 0, 0), (0, 1, 0), (1, 0, 0), (1, 1, 1)]
    w = [0.0, 0.0, 0.0]
    def predict(a,b):
        return sigmoid(w[0]*a + w[1]*b + w[2])
    def loss():
        return -sum(y*math.log(max(p,1e-12))+(1-y)*math.log(max(1-p,1e-12))
                    for a,b,y in data for p in [predict(a,b)])/len(data)
    first = loss()
    for _ in range(steps):
        grad = [0.0,0.0,0.0]
        for a,b,y in data:
            error = predict(a,b)-y
            for i, x in enumerate((a,b,1)):
                grad[i] += error*x/len(data)
        for i in range(3):
            w[i] -= rate*grad[i]
    return {"exercise":"logistic AND neuron", "steps":steps,"rate":rate,
            "initial_loss":first,"final_loss":loss(),"weights":w,
            "predictions":[{"input":[a,b],"target":y,"probability":predict(a,b),
                            "class":int(predict(a,b)>=0.5)} for a,b,y in data],
            "scope":"All four examples are training cases, not held-out tests."}

def language(train=TRAIN,test=TEST,seed=7,length=100):
    # Token 0 is an explicit unknown; all other tokens come from training.
    vocab = ["<UNK>"] + sorted(set(train))
    ids = {c:i for i,c in enumerate(vocab)}
    def encode(text): return [ids.get(c,0) for c in text]
    def decode(seq): return "".join(vocab[i] if i else "?" for i in seq)
    tr, te = encode(train), encode(test)
    counts = Counter(zip(tr,tr[1:]))
    total = Counter(tr[:-1])
    n = len(vocab)
    def probs(prev):
        return [(counts[prev,j]+1)/(total[prev]+n) for j in range(n)]
    def score(seq):
        if len(seq)<2: raise ValueError("Need two or more test tokens")
        return -sum(math.log(probs(a)[b]) for a,b in zip(seq,seq[1:]))/(len(seq)-1)
    rng=random.Random(seed)
    current=ids.get("a",1)
    generated=[current]
    for _ in range(length):
        current=rng.choices(range(n),weights=probs(current),k=1)[0]
        generated.append(current)
    a=ids.get("a",1)
    top=sorted(enumerate(probs(a)),key=lambda p:-p[1])[:5]
    return {"exercise":"add-one smoothed character bigram (not a transformer)",
            "seed":seed,"training_sha256":hashlib.sha256(train.encode()).hexdigest(),
            "test_sha256":hashlib.sha256(test.encode()).hexdigest(),
            "training_tokens":len(tr),"held_out_tokens":len(te),"vocabulary":vocab,
            "roundtrip_training":decode(tr)==train,"unknown_test_tokens":te.count(0),
            "uniform_test_loss_nats":math.log(n),"bigram_train_loss_nats":score(tr),
            "bigram_test_loss_nats":score(te),
            "probabilities_after_a":[[vocab[i],p] for i,p in top],
            "sample":decode(generated),"scope":"Small fixed corpus; no general language ability."}

def self_test():
    n=neuron()
    assert n["final_loss"]<n["initial_loss"]
    assert all(x["class"]==x["target"] for x in n["predictions"])
    b=language()
    assert b["roundtrip_training"] and b["bigram_test_loss_nats"]<b["uniform_test_loss_nats"]
    assert b==language()
    assert language("aaaa","az")["unknown_test_tokens"]==1
    print("PASS: AND learning, exact token roundtrip, held-out bigram baseline, seed and unknown-token handling")

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("exercise",nargs="?",choices=["neuron","language"],default="language")
    p.add_argument("--self-test",action="store_true")
    p.add_argument("--steps",type=int,default=1500)
    p.add_argument("--rate",type=float,default=0.8)
    p.add_argument("--seed",type=int,default=7)
    p.add_argument("--length",type=int,default=100)
    a=p.parse_args()
    if a.self_test: self_test()
    elif a.exercise=="neuron": print(json.dumps(neuron(a.steps,a.rate),indent=2))
    else: print(json.dumps(language(seed=a.seed,length=a.length),indent=2))
