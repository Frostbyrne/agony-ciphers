import glob,gzip,random,re,json,sys,itertools
sys.path.insert(0,'src'); import shiftscan as S
random.seed(4)
pages=[gzip.open(f,'rt').read() for f in sorted(glob.glob('data/pages/*.txt.gz'))]
def shuffle_page(t):
    toks=t.split(); letters=[c for w in toks for c in w if c.isalpha()]; random.shuffle(letters); it=iter(letters)
    return ' '.join(''.join(next(it) if c.isalpha() else c for c in w) for w in toks)
shuf=[shuffle_page(p) for p in pages for _ in range(2)]
H=re.findall(r'[a-z]+',open('/home/frost/cold-ciphers/data/heldout/pg205.txt',errors='ignore').read().lower())
AB='abcdefghijklmnopqrstuvwxyz'; synth=[]
for i in range(150):
    n=random.randint(8,30); j=random.randrange(len(H)-n); msg=H[j:j+n]
    k=random.choice(list(range(1,26))+['atbash']); tb=str.maketrans(AB,AB[::-1]) if k=='atbash' else str.maketrans(AB,AB[k:]+AB[:k])
    ct=' '.join(w.translate(tb) for w in msg); page=random.choice(pages); cut=len(page)//2
    synth.append((page[:cut]+' PERSONAL. '+ct+' '+page[cut:],ct))
res=[]
for win,rmin,ml,md in itertools.product((8,10),(0.5,0.6),(4,),(3,4)):
    P=dict(WIN=win,R_MIN=rmin,R0_MAX=0.25,MINLEN=ml,MIN_DISTINCT=md)
    fp=sum(len(S.scan(p,P)) for p in shuf)/len(shuf)
    rec=sum(any(ct.split()[0] in h['text'] or ct.split()[-1] in h['text'] for h in S.scan(pg,P)) for pg,ct in synth)/len(synth)
    res.append(dict(P=P,fp_per_page=fp,recall=rec)); print(P,'fp/page %.3f recall %.2f'%(fp,rec),flush=True)
json.dump(res,open('results/grid_v7b.json','w'),indent=1)
