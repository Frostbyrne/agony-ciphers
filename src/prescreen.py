"""Cheap prescreen of candidate ads: simple keys + quick mono SA (+ periodic polyalphabetic if periodic IC signal).
Survivor if best English word rate >= 0.5 with >= 3 distinct words. Usage: prescreen.py candidates.jsonl out.jsonl"""
import sys,os,json,re
from concurrent.futures import ProcessPoolExecutor
sys.path.insert(0,os.path.dirname(__file__)); import battery as B
def ic(s):
    from collections import Counter
    n=len(s); return sum(v*(v-1) for v in Counter(s).values())/(n*(n-1)) if n>1 else 0
def periodic_signal(ct):
    best=0
    for p in range(2,9):
        cols=[ct[i::p] for i in range(p)]
        if min(map(len,cols))<5: break
        best=max(best,sum(ic(c) for c in cols)/p)
    return ic(ct)<0.055 and best>=0.062
def one(c):
    ct=''.join(B.words_of(c['text']))
    fams=['simple','mono']+(['poly'] if periodic_signal(ct) else [])
    r=B.solve(c['text'],effort=0.33,families=tuple(fams))
    if not r: return None
    p=max(r.values(),key=lambda x:(round(x['word_rate'],3),x['score']))
    c.update(pre_family=p['family'],pre_rate=round(p['word_rate'],3),pre_distinct=p['distinct'],pre_pt=' '.join(p['words'])[:200],poly_tried='poly' in fams)
    return c
if __name__=='__main__':
    cands=[json.loads(l) for l in open(sys.argv[1])]
    seen=set(); cands=[c for c in cands if not (c['text'] in seen or seen.add(c['text']))]
    logf=sys.argv[2]+'.all'; done=set()
    if os.path.exists(logf): done={json.loads(l)['text'] for l in open(logf)}
    cands=[c for c in cands if c['text'] not in done]; print('to screen',len(cands),'already',len(done),flush=True)
    out=open(sys.argv[2],'a'); allf=open(logf,'a'); n=0
    with ProcessPoolExecutor(2) as ex:
        for c in ex.map(one,cands,chunksize=8):
            if c is None: continue
            n+=1; allf.write(json.dumps({k:c[k] for k in ('text','pre_family','pre_rate','pre_distinct')})+'\n'); allf.flush()
            if c['pre_rate']>=0.5 and c['pre_distinct']>=3: out.write(json.dumps(c)+'\n'); out.flush()
    print('screened',n)
