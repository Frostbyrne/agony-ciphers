"""Calibrate LANG_MAX on synthetic data BEFORE touching newspapers:
 negatives = natural-language word windows (9 languages, held-out halves of corpora), 8-30 words;
 positives = English windows (held-out) under random monoalphabetic substitution, word-divided.
Choose LANG_MAX so that >=99% of natural-language windows score above it; report positive recall."""
import random,re,glob,os,json,sys,unicodedata
sys.path.insert(0,'src'); import detector as D
random.seed(77)
def clean(t):
    t=unicodedata.normalize('NFKD',t); t=''.join(c for c in t if not unicodedata.combining(c)).lower()
    return re.sub(r'[^a-z]+',' ',t).split()
neg=[];pos=[]
for f in sorted(glob.glob('data/lang/*.txt')):
    w=clean(open(f,errors='ignore').read()); w=w[len(w)//2:]   # second half: less overlap with model training is impossible (models use all); conservative
    for _ in range(300):
        n=random.randint(8,30); i=random.randrange(len(w)-n); neg.append(w[i:i+n])
heldout=clean(open('/home/frost/cold-ciphers/data/heldout/pg205.txt',errors='ignore').read())
for _ in range(1500):
    n=random.randint(8,30); i=random.randrange(len(heldout)-n); ws=heldout[i:i+n]
    k=list('abcdefghijklmnopqrstuvwxyz'); random.shuffle(k); m=dict(zip('abcdefghijklmnopqrstuvwxyz',k))
    pos.append([''.join(m[c] for c in x) for x in ws])
ns=sorted(D.best_lang(x)[0] for x in neg); ps=sorted(D.best_lang(x)[0] for x in pos)
thr=ns[int(0.01*len(ns))]
rec=sum(s<=thr for s in ps)/len(ps)
icrec=sum(D.ic(''.join(x))>=0.050 for x in pos)/len(pos)
print('LANG_MAX (1st pct of natural-language windows)',round(thr,4),' positive recall on lang filter',round(rec,3),' IC>=0.05 recall',round(icrec,3))
json.dump(dict(LANG_MAX=thr,neg_n=len(ns),pos_n=len(ps),pos_recall_lang=rec,pos_recall_ic=icrec),open('results/detector_calibration.json','w'),indent=1)
