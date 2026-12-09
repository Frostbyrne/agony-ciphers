"""Sequential application of criteria 1-2 to prescreen survivors (cheap rejections first; a PASS still requires all 20
controls). usage: verify_batch.py survivors.jsonl out.jsonl"""
import sys,os,json
from concurrent.futures import ProcessPoolExecutor
sys.path.insert(0,os.path.dirname(__file__)); import battery as B
FAMS=('simple','mono','poly')
def pick(r): return max(r.values(),key=lambda x:(round(x['word_rate'],3),x['score']))
def one(c):
    real=B.solve(c['text'],families=FAMS)
    if not real: return dict(c,stage='empty',passed=False)
    p=pick(real); fam=p['family']
    rec=dict(c,family=fam,key=p['key'],plaintext=' '.join(p['words']),score=round(p['score'],4),word_rate=round(p['word_rate'],3),distinct=p['distinct'])
    if p['word_rate']<0.6 or p['distinct']<3: return dict(rec,stage='real<0.6',passed=False)
    cw=[w.lower() for w in B.words_of(c['text'])]
    if sum(a==b for a,b in zip(cw,p['words']))>=0.5*len(cw): return dict(rec,stage='identity(plaintext)',passed=False)
    if B.ttr(c['text'])<0.5: return dict(rec,stage='repetitive(ttr<0.5)',passed=False)
    fam_max=-99; any_rate=0
    for i in range(30):
        r=B.solve(B.shuffled(c['text'],i) if i<20 else B.type_shuffled(c['text'],i),families=FAMS)
        if fam in r: fam_max=max(fam_max,r[fam]['score'])
        if r: any_rate=max(any_rate,max(v['word_rate'] for v in r.values()))
        c1=p['score']-fam_max>=0.15; c2=p['word_rate']-any_rate>=0.3
        if not (c1 and c2): return dict(rec,stage=f'control{i}',ctrl_fam_max=round(fam_max,4),ctrl_rate=round(any_rate,3),passed=False)
    return dict(rec,stage='all30',ctrl_fam_max=round(fam_max,4),ctrl_rate=round(any_rate,3),passed=True)
if __name__=='__main__':
    cs=[json.loads(l) for l in open(sys.argv[1])]; cs.sort(key=lambda c:(-c['pre_rate'],c['issue']))
    done=set()
    if os.path.exists(sys.argv[2]): done={json.loads(l)['text'] for l in open(sys.argv[2])}
    cs=[c for c in cs if c['text'] not in done]; out=open(sys.argv[2],'a')
    with ProcessPoolExecutor(2) as ex:
        for r in ex.map(one,cs):
            r.pop('context',None); out.write(json.dumps(r)+'\n'); out.flush()
            if r['passed']: print('PASS',r['issue'],r['family'],r['plaintext'][:80],flush=True)
