"""Extract ads from PERSONAL columns of a page's OCR and flag non-English ads (candidate ciphers).
flag: >=6 alphabetic tokens, >=30 letters, exact English-word rate (tokens >=3 letters) <= 0.30 within the ad's longest
non-English run, and run length >= 6 tokens. Context-only detector; family-agnostic (battery decides)."""
import re,json,os
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EN=set(json.load(open(os.path.join(ROOT,'data/langmodels.json')))['english_words'])
HEAD=re.compile(r'(?m)^[^a-z\n]{0,12}P[EB]R[S5]ON[A4]L[S5]?\b[^a-z\n]{0,20}$|\bPERSONALS?\.?\s*$|^PERSONAL\.?$',re.M)
NEXT=re.compile(r'(?m)^\s*(MATRIMONIAL|LOST AND FOUND|LOST\.|FOUND\.|REWARDS?\.?|SPECIAL NOTICES|BOARDERS WANTED|HELP WANTED|SITUATIONS WANTED|AMUSEMENTS|DIED\.|MARRIED\.|BORN\.)\b')
def columns(text):
    out=[]
    for m in HEAD.finditer(text):
        s=m.end(); n=NEXT.search(text,s); e=min(n.start() if n else len(text),s+15000); out.append(text[s:e])
    return out
def split_ads(col):
    return [a.strip() for a in re.split(r'\n(?=[A-Z][A-Za-z0-9 .,&\'*]{0,30}\.?\s*[-—?]{1,2})',col) if a.strip()]
def tok(a): return [(t,re.sub('[^a-z]','',t.lower())) for t in re.findall(r'\S+',re.sub(r'[-—]+',' ',a))]
def flag(ad):
    ts=[(raw,w) for raw,w in tok(ad) if w and re.fullmatch(r"[\"'(]?[A-Za-z]+[.,;:!?'\")]*",raw)]
    best=[];cur=[]
    for raw,w in ts:
        if len(w)>=3 and w in EN and not (raw.isupper() and len(w)<=2):
            if len(cur)>len(best): best=cur
            cur=[]
        else: cur.append((raw,w))
    if len(cur)>len(best): best=cur
    # allow short English-looking runs inside (ciphers produce chance words): merge by rate over window
    ws=[w for _,w in ts]; n=len(ws); bestw=None
    for i in range(n):
        for j in range(i+6,min(n,i+80)+1):
            big=[w for w in ws[i:j] if len(w)>=3]
            if len(big)<5: continue
            r=sum(w in EN for w in big)/len(big)
            L=sum(len(w) for w in ws[i:j])
            if r<=0.30 and L>=30 and (bestw is None or j-i>bestw[1]-bestw[0]): bestw=(i,j,r)
    if not bestw: return None
    i,j,r=bestw; return dict(text=' '.join(raw for raw,_ in ts[i:j]),rate=round(r,3),n_tokens=j-i)
def scan(text):
    out=[]
    for col in columns(text):
        for ad in split_ads(col):
            f=flag(ad)
            if f: f['ad']=ad[:600]; out.append(f)
    return out
