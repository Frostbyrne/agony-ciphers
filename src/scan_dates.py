"""Production scan: one page per issue (front page by default) for a title over a date range, via loc.gov,
respecting 20 JSON requests/min. Runs the frozen detector; appends to results/pages_scanned.jsonl and results/candidates.jsonl."""
import sys,json,datetime,os,gzip
sys.path.insert(0,'src'); import detector as D, fetch_page as F
lccn,d0,d1=sys.argv[1],sys.argv[2],sys.argv[3]; seq=int(sys.argv[4]) if len(sys.argv)>4 else 1; title=sys.argv[5] if len(sys.argv)>5 else lccn
done=set()
if os.path.exists('results/pages_scanned.jsonl'):
    for l in open('results/pages_scanned.jsonl'): done.add(json.loads(l)['id'])
logf=open('results/pages_scanned.jsonl','a'); candf=open('results/candidates.jsonl','a')
d=datetime.date.fromisoformat(d0); end=datetime.date.fromisoformat(d1); n=0
while d<=end:
    pid=f'{lccn}/{d.isoformat()}/seq{seq}'
    if pid not in done:
        t=F.page_text(lccn,d.isoformat(),seq)
        if t is not None:
            os.makedirs('data/pages',exist_ok=True)
            with gzip.open(f"data/pages/{pid.replace('/','_')}.txt.gz",'wt') as g: g.write(t)
            q,segs=D.segments(t); hits=[s for s in segs if D.accept(s)]
            logf.write(json.dumps(dict(id=pid,title=title,date=d.isoformat(),q=round(q,3),n_segments=len(segs),n_hits=len(hits)))+'\n'); logf.flush()
            for s in hits:
                s2={k:v for k,v in s.items() if k!='words'}; s2.update(id=pid,title=title,date=d.isoformat(),url=f'https://www.loc.gov/resource/{lccn}/{d.isoformat()}/ed-1/?sp={seq}&st=text')
                candf.write(json.dumps(s2)+'\n'); candf.flush()
            n+=1
            if n%50==0: print(d,'pages',n,flush=True)
    d+=datetime.timedelta(days=1)
print('done',n)
