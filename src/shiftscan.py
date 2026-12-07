"""v7 detector: 'shift-scan' for simple-key ciphers (Caesar k=1..25 and Atbash, each forward and reversed).
For each window of WIN consecutive alphabetic tokens: r0 = exact English-word rate of tokens (len>=3) as printed;
r* = max over the 52 non-identity keys (x2 directions) of the same rate after decryption. Window is a hit if
r* >= R_MIN, distinct English words >= 3, and r0 <= R0_MAX. Overlapping hit windows are merged."""
import re,json,string
LM=json.load(open('data/langmodels.json')); EN=set(LM['english_words'])
P=dict(WIN=10,R_MIN=0.6,R0_MAX=0.25,MINLEN=4,MIN_DISTINCT=3)   # v7 frozen (synthetic calibration: results/grid_v7b.json)
AB=string.ascii_lowercase
KEYS=[('caesar%d'%k,str.maketrans(AB,AB[-k:]+AB[:-k])) for k in range(1,26)]+[('atbash',str.maketrans(AB,AB[::-1]))]
TOK=re.compile(r"^[\"'(\[]?[A-Za-z]+[.,;:!?'\")\]]*$")
def tokens(text):
    raw=re.findall(r"\S+",re.sub(r"[-—–]+"," ",text))
    return [(i,re.sub(r'[^A-Za-z]','',t).lower(),t) for i,t in enumerate(raw) if TOK.match(t)]
def scan(text,P=P):
    toks=tokens(text); n=len(toks); W=P['WIN']
    if n<W: return []
    words=[w for _,w,_ in toks]
    dec={name:[w.translate(tb) for w in words] for name,tb in KEYS}
    dec_rev={name:[w[::-1].translate(tb) for w in words] for name,tb in KEYS}
    ML=P.get('MINLEN',3); MD=P.get('MIN_DISTINCT',3)
    base=[(len(w)>=ML, w in EN) for w in words]
    hits=[]
    for s in range(0,n-W+1):
        big=sum(1 for b,_ in base[s:s+W] if b)
        if big<max(4,MD+1): continue
        r0=sum(1 for b,e in base[s:s+W] if b and e)/big
        if r0>P['R0_MAX']: continue
        best=None
        for name in dec:
            for d,lab in ((dec[name],'fwd'),(dec_rev[name],'rev')):
                seg=d[s:s+W]; hw=[x for x in seg if len(x)>=ML and x in EN]
                r=len(hw)/big
                if r>=P['R_MIN'] and len(set(hw))>=MD and (best is None or r>best[0]): best=(r,name,lab)
        if best: hits.append((s,s+W,best))
    # merge
    merged=[]
    for s,e,b in hits:
        if merged and s<=merged[-1][1] and merged[-1][2][1]==b[1]: merged[-1]=(merged[-1][0],e,max(merged[-1][2],b))
        else: merged.append((s,e,b))
    out=[]
    for s,e,b in merged:
        name,lab=b[1],b[2]; seg=toks[s:e]
        d=dec[name][s:e] if lab=='fwd' else dec_rev[name][s:e]
        out.append(dict(text=' '.join(r for _,_,r in seg),key=name,direction=lab,rate=round(b[0],3),decryption=' '.join(d)))
    return out
