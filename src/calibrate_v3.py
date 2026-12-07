"""Amendment v3 calibration on synthetic data only:
 negatives = held-out English windows with simulated OCR noise (char substitution/deletion/insertion at 10/20/30%);
 positives = held-out English windows under random monoalphabetic substitution (word-divided).
Features: U = L1 distance between segment letter distribution and English letter distribution (unsorted);
          F = share of tokens (len>=4) within edit distance 1 of an English word.
Thresholds: U_MIN = 99th percentile of U on OCR-noised English (30% noise); F_MAX = 1st percentile of F on noised English."""
import random,re,json,collections,sys
sys.path.insert(0,'src'); import detector as D
random.seed(5)
EN=D.EN; ENL=collections.Counter()
txt=open('/home/frost/cold-ciphers/data/corpus/pg1342.txt',errors='ignore').read().lower()
for ch in txt:
    if 'a'<=ch<='z': ENL[ch]+=1
tot=sum(ENL.values()); PEN={c:ENL[c]/tot for c in 'abcdefghijklmnopqrstuvwxyz'}
json.dump(PEN,open('data/english_letter_freq.json','w'))
byfirst=collections.defaultdict(set)
for w in EN:
    if len(w)>=3: byfirst[len(w)].add(w)
def ed1(w):
    if w in EN: return True
    L='abcdefghijklmnopqrstuvwxyz'
    for i in range(len(w)+1):
        for c in L:
            if w[:i]+c+w[i:] in EN: return True
        if i<len(w):
            if w[:i]+w[i+1:] in EN: return True
            for c in L:
                if w[:i]+c+w[i+1:] in EN: return True
    return False
def U(words):
    s=''.join(words); c=collections.Counter(s); n=len(s); return sum(abs(c[k]/n-PEN[k]) for k in PEN)
def F(words):
    ws=[w for w in words if len(w)>=4]; return sum(ed1(w) for w in ws)/max(1,len(ws))
H=re.findall(r'[a-z]+',open('/home/frost/cold-ciphers/data/heldout/pg3207.txt',errors='ignore').read().lower())
def noise(w,r):
    out=''
    for ch in w:
        x=random.random()
        if x<r*0.7: out+=random.choice('abcdefghijklmnopqrstuvwxyz')
        elif x<r*0.85: pass
        elif x<r: out+=ch+random.choice('ilt')
        else: out+=ch
    return out or ch
neg={0.1:[],0.2:[],0.3:[]}; pos=[]
for _ in range(600):
    n=random.randint(8,30); i=random.randrange(len(H)-n); ws=H[i:i+n]
    for r in neg: neg[r].append([noise(w,r) for w in ws])
    k=list('abcdefghijklmnopqrstuvwxyz'); random.shuffle(k); m=dict(zip('abcdefghijklmnopqrstuvwxyz',k)); pos.append([''.join(m[c] for c in w) for w in ws])
res={}
nU={r:sorted(U(x) for x in v) for r,v in neg.items()}; nF={r:sorted(F(x) for x in v) for r,v in neg.items()}
pU=sorted(U(x) for x in pos); pF=sorted(F(x) for x in pos)
U_MIN=nU[0.3][int(0.99*len(nU[0.3]))]; F_MAX=nF[0.3][int(0.01*len(nF[0.3]))]
rec_U=sum(u>U_MIN for u in pU)/len(pU); rec_F=sum(f<F_MAX for f in pF)/len(pF)
rec_both=sum(U(x)>U_MIN and F(x)<F_MAX for x in pos)/len(pos)
fpr={r:sum(U(x)>U_MIN and F(x)<F_MAX for x in v)/len(v) for r,v in neg.items()}
res=dict(U_MIN=U_MIN,F_MAX=F_MAX,recall_U=rec_U,recall_F=rec_F,recall_both=rec_both,false_pos_rate_noised_english=fpr,
         F_quantiles_pos=[pF[int(q*len(pF))] for q in (0.5,0.9,0.99)],F_quantiles_neg30=[nF[0.3][int(q*len(nF[0.3]))] for q in (0.01,0.05,0.5)])
print(json.dumps(res,indent=1)); json.dump(res,open('results/detector_calibration_v3.json','w'),indent=1)
