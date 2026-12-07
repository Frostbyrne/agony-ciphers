"""Polite harvester: loc.gov search (Chronicling America collection) -> page resource JSON -> OCR full text ->
pre-registered detector. ~1 request/second, exponential backoff on 429/5xx or any non-JSON (bot challenge) response,
stops after repeated challenges. Writes candidates to results/candidates.jsonl and a page log for coverage accounting.
usage: harvest.py <query> <start_year> <end_year> <max_pages> [partof_title filter substring]"""
import sys,json,time,urllib.request,urllib.parse,os,re
sys.path.insert(0,'src'); import detector as D
UA={'User-Agent':'agony-cipher-research/0.1 (academic research; ~1 req/s)'}
def get(url,tries=5):
    d=2
    for t in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url,headers=UA),timeout=60) as r:
                b=r.read()
            time.sleep(1.0)
            return json.loads(b)
        except Exception as e:
            time.sleep(d); d*=2
    return None
q,y0,y1,maxp=sys.argv[1],sys.argv[2],sys.argv[3],int(sys.argv[4]); tfilt=sys.argv[5].lower() if len(sys.argv)>5 else ''
os.makedirs('results',exist_ok=True)
logf=open('results/pages_scanned.jsonl','a'); candf=open('results/candidates.jsonl','a')
done=set()
if os.path.exists('results/pages_scanned.jsonl'):
    for l in open('results/pages_scanned.jsonl'):
        try: done.add(json.loads(l)['id'])
        except: pass
page=1; n=0; fails=0
while n<maxp:
    url=f"https://www.loc.gov/collections/chronicling-america/?q={urllib.parse.quote(q)}&dates={y0}/{y1}&fo=json&c=100&sp={page}"
    d=get(url)
    if not d: fails+=1; 
    if not d and fails>=3: print('search failing; stopping'); break
    if not d: continue
    res=d.get('results',[])
    if not res: break
    for r in res:
        if n>=maxp: break
        pid=r.get('id')
        if not pid or pid in done: continue
        title=(r.get('partof_title') or [''])[0]
        if tfilt and tfilt not in title.lower(): continue
        rj=get(pid.replace('http://','https://')+'&fo=json' if '?' in pid else pid+'?fo=json')
        ft=((rj or {}).get('resource') or {}).get('fulltext_file')
        if not ft: continue
        tj=get(ft)
        if not tj: continue
        text=next(iter(tj.values())).get('full_text','')
        qual,segs=D.segments(text)
        hits=[s for s in segs if D.accept(s)]
        logf.write(json.dumps(dict(id=pid,title=title,date=r.get('date'),q=round(qual,3),n_segments=len(segs),n_hits=len(hits)))+'\n'); logf.flush()
        for s in hits:
            s2={k:v for k,v in s.items() if k!='words'}; s2.update(id=pid,title=title,date=r.get('date'),query=q)
            candf.write(json.dumps(s2)+'\n'); candf.flush()
        n+=1; done.add(pid)
        if n%25==0: print('pages',n,'hits so far',sum(1 for _ in open('results/candidates.jsonl')),flush=True)
    page+=1
print('scanned',n)
