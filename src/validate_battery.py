"""V1 (Clay real ads with known readings) and V2 (synthetic) validation of the battery. Writes results/validation_battery.json"""
import sys,os,re,json,random,string,time
from concurrent.futures import ProcessPoolExecutor
sys.path.insert(0,os.path.dirname(__file__)); import battery as B
AB=string.ascii_uppercase
def pick(res): return max(res.values(),key=lambda r:(round(r['word_rate'],3),r['score'])) if res else None
def acc(words,truth):
    return sum(a==b for a,b in zip(words,truth))/max(1,len(truth))
def job(args):
    tag,ct,truth,seed=args
    r=B.solve(ct,seed=seed); p=pick(r)
    if p is None: return dict(tag=tag,ok=False)
    pw=p['words'] if p['family']!='playfair' else None
    a=acc(pw,truth) if pw else (1.0 if ''.join(truth).upper().replace('J','I') in p['pt'].upper().replace('X','')[:0]+p['pt'].upper() else 0.0)
    if p['family']=='playfair':   # compare letter-level, ignoring padding X's
        pt=p['pt'].upper(); tr=''.join(truth).upper().replace('J','I'); m=sum(x==y for x,y in zip(pt,tr)); a=m/len(tr)
    return dict(tag=tag,picked=p['family'],acc=round(a,3),ok=a>=0.8,n_words=len(truth),pt=' '.join(p['words'])[:120])
def synth(n_per=40,seed=7):
    H=re.findall(r'[a-z]+',open(os.path.expanduser('~/cold-ciphers/data/heldout/pg205.txt'),errors='ignore').read().lower())
    rnd=random.Random(seed); out=[]
    for fam in ('simple','mono','poly','playfair'):
        for i in range(n_per):
            n=rnd.randint(8,30); j=rnd.randrange(len(H)-n); msg=H[j:j+n]; P=''.join(msg).upper()
            if fam=='simple':
                k=rnd.randrange(1,26); ct=' '.join(w.upper().translate(str.maketrans(AB,AB[k:]+AB[:k])) for w in msg)
            elif fam=='mono':
                k=list(AB); rnd.shuffle(k); ct=' '.join(w.upper().translate(str.maketrans(AB,''.join(k))) for w in msg)
            elif fam=='poly':
                per=rnd.randint(2,8); key=[rnd.randrange(26) for _ in range(per)]; c=''.join(AB[(AB.index(ch)+key[q%per])%26] for q,ch in enumerate(P))
                it=iter(c); ct=' '.join(''.join(next(it) for _ in w) for w in msg)
            else:
                P2=P.replace('J','I'); pairs=[];q=0
                while q<len(P2):
                    a=P2[q]; b=P2[q+1] if q+1<len(P2) else 'X'
                    if a==b: b='X'; q+=1
                    else: q+=2
                    pairs.append(a+b)
                sq=[c for c in AB if c!='J']; rnd.shuffle(sq); pos={c:(i//5,i%5) for i,c in enumerate(sq)}
                def enc(a,b):
                    (r1,c1),(r2,c2)=pos[a],pos[b]
                    if r1==r2: return sq[r1*5+(c1+1)%5]+sq[r2*5+(c2+1)%5]
                    if c1==c2: return sq[((r1+1)%5)*5+c1]+sq[((r2+1)%5)*5+c2]
                    return sq[r1*5+c2]+sq[r2*5+c1]
                ct=''.join(enc(p[0],p[1]) for p in pairs); msg=[''.join(p for p in pairs).lower()]
            out.append((f'synth:{fam}:{len("".join(msg))}',ct,msg,i+1))
    return out
def clay():
    t=open('data/clay/clay.txt',encoding='utf-8',errors='ignore').read()
    parts=re.split(r'\n(\d{1,4})\.--_([^_]+)_\.?\n',t); ads={int(parts[i]):parts[i+2].strip() for i in range(1,len(parts)-2,3)}
    v7=json.load(open('results/clay_eval_v7.json'))['detected']; out=[]
    for n,h in v7.items():
        if h['rate']>=0.8: out.append((f'clay:{n}:{h["key"]}',h['text'],h['decryption'].split(),1))
    # Fanny series: reciprocal key a-g<->h-n, o-t<->u-z (Zaytsev, cyphersolver #1403); truth = key applied
    tb=str.maketrans('abcdefghijklmnopqrstuvwxyz','hijklmnabcdefguvwxyzopqrst')
    fanny=' '.join(ads[n] for n in (466,467,520,539,753))
    cw=[w for w in re.findall(r"[A-Za-z']+",fanny) if w not in ('THIRTEEN','THIRTEENTH')]
    cw=[re.sub("[^A-Za-z]","",w) for w in cw]; cw=[w for w in cw if w]
    out.append(('clay:fanny466-753:reciprocal',' '.join(cw),[w.lower().translate(tb) for w in cw],1))
    return out
if __name__=='__main__':
    os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    jobs=clay()+synth(int(sys.argv[1]) if len(sys.argv)>1 else 40)
    t0=time.time(); res=[]
    with ProcessPoolExecutor(2) as ex:
        for r in ex.map(job,jobs): res.append(r); print(r['tag'],r.get('picked'),r.get('acc'),flush=True)
    summ={}
    for r in res:
        g=r['tag'].split(':')[0]+':'+(r['tag'].split(':')[1] if r['tag'].startswith('synth') else 'real')
        s=summ.setdefault(g,[0,0]); s[0]+=r['ok']; s[1]+=1
    json.dump(dict(summary={k:f'{a}/{b}' for k,(a,b) in summ.items()},rows=res,seconds=time.time()-t0),open('results/validation_battery.json','w'),indent=1)
    print(summ)
