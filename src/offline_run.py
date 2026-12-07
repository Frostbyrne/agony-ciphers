"""Offline analysis of cached page texts with both detectors (v5.1 pre-registered, v6 exploratory),
then confirmation of every candidate. Outputs results/offline_<ver>_candidates.jsonl and _confirmed.jsonl."""
import gzip,glob,json,sys,os
sys.path.insert(0,'src')
import detector as D5, detector_v6 as D6, confirm as C
for ver,D in (('v51',D5),('v6',D6)):
    cands=[]
    for f in sorted(glob.glob('data/pages/*.txt.gz')):
        pid=os.path.basename(f)[:-7]; t=gzip.open(f,'rt').read()
        q,segs=D.segments(t)
        for s in segs:
            if D.accept(s):
                lccn,date,seq=pid.split('_')
                cands.append(dict(id=pid,date=date,url=f'https://www.loc.gov/resource/{lccn}/{date}/ed-1/?sp={seq[3:]}&st=text',text=s['text'],ic=s['ic'],lang=s['lang'],letters=s['letters']))
    with open(f'results/offline_{ver}_candidates.jsonl','w') as o:
        for c in cands: o.write(json.dumps(c)+'\n')
    done={}
    cf=f'results/offline_{ver}_confirmed.jsonl'
    if os.path.exists(cf):
        for l in open(cf): d=json.loads(l); done[d['id']+d['text'][:60]]=d
    with open(cf,'a') as o:
        for c in cands:
            k=c['id']+c['text'][:60]
            if k in done: continue
            r=C.confirm(c['text'],n_controls=20); c.update({kk:v for kk,v in r.items() if kk!='key'})
            o.write(json.dumps(c)+'\n'); o.flush()
    allc=[json.loads(l) for l in open(cf)]
    print(ver,'pages',len(glob.glob('data/pages/*.txt.gz')),'candidates',len(cands),'solved',sum(1 for c in allc if c.get('solved')))
