"""Keyword-Playfair dictionary attack: grid = keyword letters (dedup, I/J merged) then the rest of the alphabet,
optionally in 4 standard fill variants (row-wise, column-wise; each with reversed remainder). Scores every decryption by
English quadgrams per letter. Controls: the same attack on letter-shuffled ciphertexts (same length).
usage: playfair_keyword.py CIPHERTEXT wordlist [n_controls]"""
import sys,os,json,random,numpy as np
sys.path.insert(0,os.path.dirname(__file__)); import battery as B
A='ABCDEFGHIKLMNOPQRSTUVWXYZ'
def grid(kw,variant):
    seq=[]; 
    for c in (kw.upper().replace('J','I')+A):
        if c in A and c not in seq: seq.append(c)
    if variant==1: seq=[seq[(i%5)*5+i//5] for i in range(25)]   # column-wise fill
    return seq
def dec(ct,g):
    pos={c:divmod(i,5) for i,c in enumerate(g)}; out=[]
    for k in range(0,len(ct)-1,2):
        a,b=ct[k],ct[k+1]; (r1,c1),(r2,c2)=pos[a],pos[b]
        if r1==r2: out+= [g[r1*5+(c1-1)%5],g[r2*5+(c2-1)%5]]
        elif c1==c2: out+= [g[((r1-1)%5)*5+c1],g[((r2-1)%5)*5+c2]]
        else: out+= [g[r1*5+c2],g[r2*5+c1]]
    return ''.join(out)
def attack(ct,words,top=10):
    res=[]
    for w in words:
        for v in (0,1):
            pt=dec(ct,grid(w,v)); res.append((B.qscore(pt),w,v,pt))
    res.sort(reverse=True); return res[:top]
if __name__=='__main__':
    ct=''.join(c for c in sys.argv[1].upper() if c.isalpha()).replace('J','I')
    words=sorted({w.strip().upper() for w in open(sys.argv[2]) if w.strip().isalpha() and 3<=len(w.strip())<=20})
    nc=int(sys.argv[3]) if len(sys.argv)>3 else 20
    real=attack(ct,words)
    ctrl=[]
    for i in range(nc):
        L=list(ct); random.Random(i).shuffle(L); ctrl.append(attack(''.join(L),words,1)[0][0])
    print(json.dumps(dict(n_keywords=len(words),top=[(round(s,4),w,v,p) for s,w,v,p in real],control_best=[round(x,4) for x in ctrl],
        margin_over_max_control=round(real[0][0]-max(ctrl),4)),indent=1))
