"""Pre-registered solver battery (FIRST_DECRYPTIONS_PREREG.md). solve(text) -> per-family best results.
Score = English quadgram log-prob per scored letter (higher is better). Plaintext re-split on ciphertext word boundaries."""
import numpy as np, subprocess, tempfile, os, re, json, string
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
Q=np.fromfile(os.path.join(ROOT,'data/quadgrams_en.f32'),dtype=np.float32)
EN=set(json.load(open(os.path.join(ROOT,'data/langmodels.json')))['english_words'])
AB=string.ascii_uppercase
def qscore(s):
    a=np.frombuffer(s.encode(),dtype=np.uint8).astype(np.int64)-65
    if len(a)<4: return -99.0
    idx=((a[:-3]*26+a[1:-2])*26+a[2:-1])*26+a[3:]
    return float(Q[idx].mean())
def words_of(text): return [re.sub('[^A-Z]','',w.upper()) for w in text.split() if re.sub('[^A-Z]','',w.upper())]
def resplit(pt,lens):
    out=[];i=0
    for L in lens: out.append(pt[i:i+L].lower()); i+=L
    return out
def word_rate(ws):
    big=[w for w in ws if len(w)>=3]
    return (sum(w in EN for w in big)/len(big)) if big else 0.0, len({w for w in big if w in EN})
def _run(args):
    return subprocess.run(['nice','-n19']+args,capture_output=True,text=True,timeout=600).stdout.strip()
def solve(text,seed=1,effort=1.0,families=('simple','mono','poly','playfair')):
    ws=words_of(text); lens=[len(w) for w in ws]; ct=''.join(ws); res={}
    if len(ct)<12: return res
    variants=[('fwd',ct,lens),('rev',''.join(w[::-1] for w in ws),lens)]
    if 'simple' in families:
        best=None
        for d,c,l in variants:
            for k in range(26):
                for name,tb in (('caesar%d'%k,str.maketrans(AB,AB[k:]+AB[:k])),('atbash',str.maketrans(AB,AB[::-1]))):
                    if name=='atbash' and k: continue
                    pt=c.translate(tb); s=qscore(pt)
                    if best is None or s>best['score']: best=dict(family='simple',key=name,dir=d,score=s,pt=pt)
        res['simple']=best
    tmp=tempfile.NamedTemporaryFile('w',suffix='.txt',delete=False); tmp.close()
    try:
        for d,c,l in variants:
            open(tmp.name,'w').write(c)
            if 'mono' in families:
                o=_run([os.path.join(ROOT,'bin_monosa'),os.path.join(ROOT,'data/quadgrams_en.f32'),tmp.name,str(int(60*effort)),'60000',str(seed)]).split('\t')
                s=float(o[1])
                if 'mono' not in res or s>res['mono']['score']: res['mono']=dict(family='mono',key=o[3].strip(),dir=d,score=s,pt=o[2])
            if 'poly' in families:
                for mode,mname in ((0,'vigenere'),(1,'beaufort'),(6,'porta')):
                    for per in range(2,9):
                        if len(c)<4*per: continue
                        o=_run([os.path.join(ROOT,'bin_polysa'),os.path.join(ROOT,'data/quadgrams_en.f32'),tmp.name,str(mode),str(per),str(int(8*effort)),'60000',str(seed)]).split('\t')
                        s=float(o[1])
                        # length penalty: more key letters = more freedom; compare per family with no penalty, pre-registered controls absorb it
                        if 'poly' not in res or s>res['poly']['score']: res['poly']=dict(family='poly',key=f'{mname}:{o[3]}',dir=d,score=s,pt=o[2])
            if 'playfair' in families and d=='fwd' and len(c)%2==0 and 'J' not in c:
                o=_run([os.path.join(ROOT,'bin_playfair_sa'),os.path.join(ROOT,'data/quadgrams_en.f32'),tmp.name,str(int(10*effort)),'200000',str(seed)]).split('\t')
                res['playfair']=dict(family='playfair',key=o[2],dir=d,score=float(o[1]),pt=o[3])
    finally: os.unlink(tmp.name)
    for r in res.values():
        r['words']=resplit(r['pt'],lens) if r['family']!='playfair' else [r['pt'].lower()]
        r['word_rate'],r['distinct']=word_rate(r['words'])
    return res
def shuffled(text,i):
    import random
    ws=words_of(text); L=list(''.join(ws)); random.Random(1000+i).shuffle(L); it=iter(L)
    return ' '.join(''.join(next(it) for _ in w) for w in ws)

def type_shuffled(text,i):
    """Repetition-preserving control: letters shuffled across distinct word types; repeated words stay repeated."""
    import random
    ws=words_of(text); types=list(dict.fromkeys(ws)); L=list(''.join(types)); random.Random(5000+i).shuffle(L); it=iter(L)
    m={t:''.join(next(it) for _ in t) for t in types}
    return ' '.join(m[w] for w in ws)
def ttr(text):
    ws=[w for w in words_of(text) if len(w)>=3]; return len(set(ws))/len(ws) if ws else 0.0
