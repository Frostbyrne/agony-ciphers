"""Letter-trigram language models (en, de, fr, es, it, nl, sv, pt, la) and an English word list; saved as one JSON."""
import re,glob,json,math,collections,unicodedata,os
def clean(t):
    t=unicodedata.normalize('NFKD',t); t=''.join(c for c in t if not unicodedata.combining(c)).lower()
    a=t.find('*** start'); b=t.find('*** end'); t=t[a:b] if a>=0 and b>a else t
    return re.sub(r'[^a-z]+',' ',t)
models={}; words=collections.Counter()
extra=sorted(glob.glob('/home/frost/cold-ciphers/data/corpus/*.txt'))
for f in extra:
    words.update(w for w in clean(open(f,errors='ignore').read()).split() if len(w)>=2)
for f in sorted(glob.glob('data/lang/*.txt')):
    lang=os.path.basename(f)[:2]; t=clean(open(f,errors='ignore').read())
    if lang=='en': words.update(w for w in t.split() if len(w)>=2)
    c=models.setdefault(lang,collections.Counter())
    for w in t.split():
        s=f' {w} '
        for i in range(len(s)-2): c[s[i:i+3]]+=1
out={}
for lang,c in models.items():
    tot=sum(c.values()); out[lang]={k:math.log(v/tot) for k,v in c.items()}; out[lang]['__floor__']=math.log(0.5/tot)
json.dump(dict(trigram=out,english_words=[w for w,n in words.items() if n>=2]),open('data/langmodels.json','w'))
print({k:len(v) for k,v in out.items()},'en words',sum(1 for w,n in words.items() if n>=2))
