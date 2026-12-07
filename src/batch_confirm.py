"""Simple-key (Caesar/Atbash, fwd/rev) confirmation of batch candidates with the pre-registered v5.1 criterion
(fuzzy rate >= 0.50, >=3 distinct, beats max of 20 shuffled controls by >= 0.20). Fast; no general solver."""
import json,sys,random,re,os
sys.path.insert(0,os.path.dirname(__file__)); import confirm as C
out=sys.argv[1]; res=[]
seen=set()
for l in open(f'{out}/candidates.jsonl'):
    c=json.loads(l); k=c['path']+c.get('ver','')+c['text'][:50]
    if k in seen: continue
    seen.add(k)
    words=[re.sub(r'[^a-z]','',w.lower()) for w in c['text'].split()]; words=[w for w in words if w]
    sb=C.best_simple(words); c['simple']=sb; c['solved']=False
    if sb['rate']>=0.50 and sb['distinct']>=3:
        letters=list(''.join(words)); ctrl=[]
        for i in range(20):
            random.Random(i).shuffle(letters); it=iter(letters); cw=[''.join(next(it) for _ in w) for w in words]
            ctrl.append(C.best_simple(cw)['rate'])
        c['control_max']=max(ctrl); c['solved']=(sb['rate']-max(ctrl))>=0.20
    res.append(c)
with open(f'{out}/confirmed.jsonl','w') as o:
    for c in res: o.write(json.dumps(c)+'\n')
print('candidates',len(res),'solved',sum(c['solved'] for c in res))
