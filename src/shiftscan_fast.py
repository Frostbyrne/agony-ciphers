"""Vectorised, decision-equivalent implementation of shiftscan.scan (v7). Verified against shiftscan.py on Clay."""
import numpy as np, re
import shiftscan as S
def scan(text,P=S.P):
    toks=S.tokens(text); n=len(toks); W=P['WIN']; ML=P['MINLEN']; MD=P['MIN_DISTINCT']
    if n<W: return []
    words=[w for _,w,_ in toks]
    big=np.array([len(w)>=ML for w in words],dtype=np.int32)
    en0=np.array([len(w)>=ML and w in S.EN for w in words],dtype=np.int32)
    cs=lambda a: np.concatenate([[0],np.cumsum(a)])
    cb=cs(big); c0=cs(en0)
    nb=cb[W:]-cb[:-W]; r0=np.where(nb>0,(c0[W:]-c0[:-W])/np.maximum(nb,1),1.0)
    ok=(nb>=max(4,MD+1))&(r0<=P['R0_MAX'])
    if not ok.any(): return []
    best=[None]*len(nb)
    for name,tb in S.KEYS:
        for lab in ('fwd','rev'):
            d=[(w[::-1] if lab=='rev' else w).translate(tb) for w in words]
            e=np.array([len(x)>=ML and x in S.EN for x in d],dtype=np.int32)
            ce=cs(e); r=(ce[W:]-ce[:-W])/np.maximum(nb,1)
            cand=np.nonzero(ok&(r>=P['R_MIN']))[0]
            for s in cand:
                hw=[x for x,f in zip(d[s:s+W],e[s:s+W]) if f]
                if len(set(hw))>=MD and (best[s] is None or r[s]>best[s][0]): best[s]=(r[s],name,lab,d)
    hits=[(s,s+W,b) for s,b in enumerate(best) if b]
    merged=[]
    for s,e,b in hits:
        if merged and s<=merged[-1][1] and merged[-1][2][1]==b[1]: merged[-1]=(merged[-1][0],e,max(merged[-1][2],b,key=lambda x:x[0]))
        else: merged.append((s,e,b))
    return [dict(text=' '.join(r for _,_,r in toks[s:e]),key=b[1],direction=b[2],rate=round(float(b[0]),3),decryption=' '.join(b[3][s:e])) for s,e,b in merged]
