"""Clay evaluation v2: correct attribution (segment tokens must come from the ad's own text) and per-filter
failure diagnosis for each ground-truth cipher ad. The detector is NOT modified (independent test set)."""
import re,json,sys,collections
sys.path.insert(0,'src'); import detector_v6 as D, confirm as C
t=open('data/clay/clay.txt',encoding='utf-8',errors='ignore').read()
parts=re.split(r'\n(\d{1,4})\.--_([^_]+)_\.?\n',t)
ads={int(parts[i]):parts[i+2].strip() for i in range(1,len(parts)-2,3)}
nums=sorted(ads)
truth={1247,1248,1249,1250,1387,1454,1701,1705,1650,1651,1660,1666,1670,1680,1681,1696,1697,1698,1702,1703,1734,1735,1739,1747,1764,1765,1731,1762,1767,1561}
def run(n):
    k=nums.index(n); before=' '.join(ads[m] for m in nums[max(0,k-3):k]); after=' '.join(ads[m] for m in nums[k+1:k+4])
    ctx=before+' '+ads[n]+' '+after
    own=set(re.findall(r'\S+',re.sub(r'[-\u2014\u2013]+',' ',ads[n])))
    q,segs=D.segments(ctx)
    owntoks=[w for w in re.findall(r'\S+',re.sub(r'[-\u2014\u2013]+',' ',ads[n])) if re.search('[A-Za-z]',w)]
    def cover(s):
        st=set(s['text'].split()); return sum(w in st for w in owntoks)/max(1,len(owntoks))
    mine=[s for s in segs if cover(s)>=0.5]
    return q,mine
det=set(); diag={}
for n in nums:
    q,mine=run(n)
    acc=[s for s in mine if D.accept(s)]
    if acc: det.add(n)
    if n in truth:
        why=[]
        if q<D.PREREG['Q_MIN']: why.append('page_q')
        if not mine: why.append('no_opaque_segment(>=6 tokens,>=40 letters,local_q)')
        for s in mine:
            f=[]
            if s['ic']<D.PREREG['IC_MIN']: f.append('ic')
            if s['lang'][0]>D.PREREG['LANG_MAX']: f.append('lang')
            if D.profile_dist(s['words'])<=0.7821: f.append('profile')
            if not (2.5<=s['mean_len']<=9): f.append('meanlen')
            why.append('seg:'+('+'.join(f) if f else 'ACCEPTED'))
        diag[n]=dict(detected=bool(acc),why=why,ad=ads[n][:90])
tp=det&truth
print('ads',len(ads),'detected',len(det),'truth',len(truth),'TP',len(tp),'recall %.2f'%(len(tp)/len(truth)))
c=collections.Counter(w.split(':')[0] if not w.startswith('seg') else w for d in diag.values() if not d['detected'] for w in d['why'])
print('miss reasons:',c.most_common())
for n,d in sorted(diag.items()): print(n,d['detected'],d['why'],'|',d['ad'][:70])
solved={}
for n in sorted(det):
    q,mine=run(n); txt=max((s['text'] for s in mine if D.accept(s)),key=len)
    r=C.confirm(txt,n_controls=20); solved[n]=dict(in_truth=n in truth,solved=r.get('solved'),method=r.get('method'),rate=round(r['rate'],2),text=txt,decryption=r['decryption'])
json.dump(dict(n_ads=len(ads),truth=sorted(truth),detected=sorted(det),tp=sorted(tp),diagnosis=diag,solved=solved),open('results/clay_eval_v6.json','w'),indent=1,ensure_ascii=False)
print('detected & solved:',[(n,v['solved'],v['method'],'T' if v['in_truth'] else '-') for n,v in solved.items()])
