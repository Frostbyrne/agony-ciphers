"""Stream a Chronicling America bulk-OCR batch (tar.bz2) from stdin; for every page ocr.txt run detector v5.1
(pre-registered) and v6 (exploratory); write candidates. Usage: curl ... | python3 batch_process.py BATCHNAME OUTDIR"""
import sys,tarfile,json,os,re
sys.path.insert(0,os.path.dirname(__file__))
import detector as D5, detector_v6 as D6
name,out=sys.argv[1],sys.argv[2]; os.makedirs(out,exist_ok=True)
cf=open(f'{out}/candidates.jsonl','w'); stats=dict(batch=name,pages=0,by_lccn={})
tf=tarfile.open(fileobj=sys.stdin.buffer,mode='r|bz2')
for m in tf:
    if not m.isfile() or not m.name.endswith('ocr.txt'): continue
    t=tf.extractfile(m).read().decode('utf-8','ignore')
    parts=m.name.split('/'); 
    try:
        i=parts.index('data'); lccn=parts[i+1]; issue=parts[i+3]; seq=parts[i+4]
    except Exception: lccn,issue,seq='?','?','?'
    stats['pages']+=1; stats['by_lccn'][lccn]=stats['by_lccn'].get(lccn,0)+1
    for ver,D in (('v51',D5),('v6',D6)):
        q,segs=D.segments(t)
        for s in segs:
            if D.accept(s):
                cf.write(json.dumps(dict(ver=ver,batch=name,lccn=lccn,issue=issue,seq=seq,path=m.name,page_q=round(q,3),text=s['text'],ic=round(s['ic'],4),letters=s['letters']))+'\n')
json.dump(stats,open(f'{out}/stats.json','w'))
print(stats['pages'],'pages')
