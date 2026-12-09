"""End-to-end recall by cipher family: synthetic enciphered personals (10-30 words of held-out English, 3% OCR letter noise)
inserted as an ad line into real Herald OCR pages; pipeline = personals.scan_a2 (+A3 shift route) -> prescreen -> verify_batch.
Recovered = verified pass AND >=80% of plaintext words correct."""
import sys,os,json,random,re,string,glob,gzip
from concurrent.futures import ProcessPoolExecutor
sys.path.insert(0,os.path.dirname(__file__)); import personals as PS, prescreen as PR, verify_batch as V, shiftscan_fast as F
AB=string.ascii_uppercase
H=re.findall(r'[a-z]+',open(os.path.expanduser('~/cold-ciphers/data/heldout/pg205.txt'),errors='ignore').read().lower())
PAGES=[gzip.open(f,'rt').read() for f in sorted(glob.glob('data/pages/*.gz'))]
def make(fam,i):
    rnd=random.Random(900+i*7+hash(fam)%97); n=rnd.randint(10,30); j=rnd.randrange(len(H)-n); msg=H[j:j+n]; P=''.join(msg).upper()
    if fam=='simple': k=rnd.randrange(1,26); c=P.translate(str.maketrans(AB,AB[k:]+AB[:k]))
    elif fam=='mono': k=list(AB); rnd.shuffle(k); c=P.translate(str.maketrans(AB,''.join(k)))
    else:
        per=rnd.randint(2,8); key=[rnd.randrange(26) for _ in range(per)]; c=''.join(AB[(AB.index(ch)+key[q%per])%26] for q,ch in enumerate(P))
    c=''.join(AB[rnd.randrange(26)] if rnd.random()<0.03 else ch for ch in c)
    it=iter(c); ct=' '.join(''.join(next(it) for _ in w) for w in msg)
    page=PAGES[i%len(PAGES)]; lines=page.split('\n'); pos=rnd.randrange(len(lines))
    ad=f"{rnd.choice(['ALPHA','DORA','ROSE','J. B.','EDWIN'])}.--{ct}. {rnd.choice('ABCDEFGHJ')}."
    return '\n'.join(lines[:pos]+[ad]+lines[pos:]),ct,msg
def run(args):
    fam,i=args; page,ct,msg=make(fam,i)
    first=ct.split()[0]
    cands=[h for h in PS.scan_a2(page) if first in h['text'] or ct.split()[-1] in h['text']]
    stage='not_flagged'; res=None
    if cands:
        stage='flagged'
        surv=[]
        for h in cands:
            c=PR.one(dict(h))
            if c and c['pre_rate']>=0.5 and c['pre_distinct']>=3: surv.append(c)
        for h in F.scan(page,dict(F.S.P,R_MIN=0.5)):
            if first in h['text'] or ct.split()[-1] in h['text']: surv.append(dict(text=h['text'],pre_rate=h['rate'],issue='synth',seq=0))
        if surv:
            stage='prescreened'
            for c in surv:
                r=V.one(dict(c))
                if r['passed']:
                    pw=r['plaintext'].split(); acc=sum(w in msg for w in pw)/max(1,len(msg))
                    stage='verified' if acc>=0.8 else 'verified_wrong'; res=r['plaintext'][:100]; break
    return dict(family=fam,i=i,n_words=len(msg),stage=stage,pt=res)
if __name__=='__main__':
    N=int(sys.argv[1]); jobs=[(f,i) for f in ('simple','mono','poly') for i in range(N)]
    out=[]
    with ProcessPoolExecutor(2) as ex:
        for r in ex.map(run,jobs): out.append(r); print(r['family'],r['n_words'],r['stage'],flush=True)
    summ={}
    for r in out:
        s=summ.setdefault(r['family'],{}); s[r['stage']]=s.get(r['stage'],0)+1
    json.dump(dict(N=N,summary=summ,rows=out),open('results/recall_pipeline.json','w'),indent=1); print(summ)
