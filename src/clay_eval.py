"""Independent recall/precision test on Alice Clay, 'The Agony Column of the Times 1800-1870' (Gutenberg #54658).
Ground truth positives = ads Clay's preface identifies as enciphered. Each ad is run through the FROZEN detector
(the ad embedded with its neighbouring ads as page context) and the confirmation procedure."""
import re,json,sys
sys.path.insert(0,'src'); import detector as D, confirm as C
t=open('data/clay/clay.txt',encoding='utf-8',errors='ignore').read()
parts=re.split(r'\n(\d{1,4})\.--_([^_]+)_\.?\n',t)
ads={}
for i in range(1,len(parts)-2,3):
    ads[int(parts[i])]=dict(date=parts[i+1],text=parts[i+2].strip())
print('ads parsed',len(ads))
truth={1247,1248,1249,1250,1387,1454,1701,1705,1650,1651,1660,1666,1670,1680,1681,1696,1697,1698,1702,1703,1734,1735,1739,1747,1764,1765,1731,1762,1767,1561}
nums=sorted(ads); res={}
for k,n in enumerate(nums):
    ctx=' '.join(ads[m]['text'] for m in nums[max(0,k-3):k+4])     # page-like context: 3 ads either side
    q,segs=D.segments(ctx)
    me=[s for s in segs if s['text'][:30] in ads[n]['text'] or any(w in ads[n]['text'] for w in s['text'].split()[:3])]
    hits=[s for s in me if D.accept(s)]
    res[n]=dict(detected=bool(hits),texts=[h['text'] for h in hits])
det={n for n,r in res.items() if r['detected']}
tp=det&truth
print('detected ads',len(det),'| ground-truth cipher ads',len(truth&set(ads)),'| detected among truth',len(tp))
# solve detected ads
solved={}
for n in sorted(det):
    txt=max(res[n]['texts'],key=len)
    r=C.confirm(txt,n_controls=20)
    solved[n]=dict(solved=r.get('solved',False),method=r.get('method'),rate=round(r['rate'],2),decryption=r['decryption'][:160],text=txt[:160],in_truth=n in truth)
    print(n,'TRUTH' if n in truth else '     ',r.get('solved'),r.get('method'),round(r['rate'],2),'|',txt[:60],'->',r['decryption'][:70],flush=True)
json.dump(dict(n_ads=len(ads),truth=sorted(truth),detected=sorted(det),solved=solved),open('results/clay_eval.json','w'),indent=1)
