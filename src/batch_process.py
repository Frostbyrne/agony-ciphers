"""Stream a Chronicling America bulk-OCR batch (tar.bz2) from stdin and run the frozen v7 shift-scan detector on
selected pages (LCCN filter, page-sequence filter). Usage:
  curl URL | python3 batch_process.py BATCH OUTDIR BUDGET_SECONDS LCCN|any SEQS(e.g. 1 or 1,2 or any)"""
import sys,tarfile,json,os,time,re
sys.path.insert(0,os.path.dirname(__file__))
import shiftscan_fast as F
name,out,BUDGET,LCCN,SEQS=sys.argv[1],sys.argv[2],float(sys.argv[3]),sys.argv[4],sys.argv[5]
seqs=None if SEQS=='any' else {int(x) for x in SEQS.split(',')}
os.makedirs(out,exist_ok=True); T0=time.time()
cf=open(f'{out}/candidates.jsonl','w'); stats=dict(batch=name,lccn=LCCN,seqs=SEQS,pages_seen=0,pages_scanned=0,issues=[],completed=False,detector='v7 shiftscan (frozen)')
tf=tarfile.open(fileobj=sys.stdin.buffer,mode='r|bz2')
for m in tf:
    if not m.isfile() or not m.name.endswith('ocr.txt'): continue
    stats['pages_seen']+=1
    parts=m.name.split('/')
    if len(stats.setdefault('sample_names',[]))<5: stats['sample_names'].append(m.name)
    # layout: <lccn>/<YYYY>/<MM>/<DD>/ed-<e>/seq-<n>/ocr.txt
    try:
        k=next(i for i,p in enumerate(parts) if re.fullmatch(r'sn\d+',p))
        lccn=parts[k]; issue=f"{parts[k+1]}-{parts[k+2]}-{parts[k+3]}"; seq=int(parts[k+5].split('-')[1])
    except Exception: continue
    if LCCN!='any' and lccn!=LCCN: continue
    if seqs and seq not in seqs: continue
    if time.time()-T0>BUDGET: break
    t=tf.extractfile(m).read().decode('utf-8','ignore'); stats['pages_scanned']+=1; stats['issues'].append(issue)
    for h in F.scan(t):
        h.update(batch=name,lccn=lccn,issue=issue,seq=seq,path=m.name); cf.write(json.dumps(h)+'\n'); cf.flush()
else:
    stats['completed']=True
stats['seconds']=time.time()-T0; stats['n_issues']=len(set(stats['issues'])); stats['date_range']=[min(stats['issues']),max(stats['issues'])] if stats['issues'] else None
del stats['issues']; json.dump(stats,open(f'{out}/stats.json','w'),indent=1)
print(json.dumps(stats))
