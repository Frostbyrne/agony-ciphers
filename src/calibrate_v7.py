"""Calibrate v7 on synthetic data: false-positive rate on (a) letter-shuffled real OCR pages (cached Herald pages:
words kept in place, letters shuffled across the page - destroys any cipher, keeps OCR-like token shapes) and
(b) real Herald OCR pages as printed (upper bound on FP, since real ciphers are rare); recall on synthetic Caesar/Atbash
encrypted held-out English messages (8-30 words) inserted into Herald page text."""
import glob,gzip,random,re,json,sys
sys.path.insert(0,'src'); import shiftscan as S
random.seed(3)
pages=[gzip.open(f,'rt').read() for f in sorted(glob.glob('data/pages/*.txt.gz'))]
def shuffle_page(t):
    toks=t.split(); letters=[c for w in toks for c in w if c.isalpha()]; random.shuffle(letters); it=iter(letters)
    return ' '.join(''.join(next(it) if c.isalpha() else c for c in w) for w in toks)
fp_shuf=sum(len(S.scan(shuffle_page(p))) for p in pages for _ in range(3))/(3*len(pages))
fp_real=[len(S.scan(p)) for p in pages]
H=re.findall(r'[a-z]+',open('/home/frost/cold-ciphers/data/heldout/pg205.txt',errors='ignore').read().lower())
AB='abcdefghijklmnopqrstuvwxyz'; rec=0; N=300
for i in range(N):
    n=random.randint(8,30); j=random.randrange(len(H)-n); msg=H[j:j+n]
    k=random.choice(list(range(1,26))+['atbash'])
    tb=str.maketrans(AB,AB[::-1]) if k=='atbash' else str.maketrans(AB,AB[k:]+AB[:k])
    ct=' '.join(w.translate(tb) for w in msg)
    page=random.choice(pages); cut=len(page)//2
    hits=S.scan(page[:cut]+' PERSONAL. '+ct+' '+page[cut:])
    rec+=any(ct.split()[0] in h['text'] or ct.split()[-1] in h['text'] for h in hits)
res=dict(params=S.P,pages=len(pages),fp_per_shuffled_page=fp_shuf,hits_per_real_page_mean=sum(fp_real)/len(fp_real),recall_synthetic=rec/N)
print(json.dumps(res,indent=1)); json.dump(res,open('results/calibration_v7.json','w'),indent=1)
