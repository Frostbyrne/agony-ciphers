"""Stream a Chronicling America bulk-OCR batch (tar.bz2) from stdin and run the frozen v7 shift-scan detector on
selected pages (LCCN filter, page-sequence filter). Usage:
  curl URL | python3 batch_process.py BATCH OUTDIR BUDGET_SECONDS LCCN|any SEQS(e.g. 1 or 1,2 or any)"""
import sys,tarfile,json,os,time,re
sys.path.insert(0,os.path.dirname(__file__))
import shiftscan_fast as F
import personals as PS, confirm as C
MODE=os.environ.get('SCAN_MODE','v7')
SHARD,NSH=(int(x) for x in os.environ.get('SHARD','0/1').split('/'))
PIDX=[0]
name,out,BUDGET,LCCN,SEQS=sys.argv[1],sys.argv[2],float(sys.argv[3]),sys.argv[4],sys.argv[5]
seqs=None if SEQS=='any' else {int(x) for x in SEQS.split(',')}
os.makedirs(out,exist_ok=True); T0=time.time()
cf=open(f'{out}/candidates.jsonl','w'); stats=dict(shard=os.environ.get('SHARD','0/1'),batch=name,lccn=LCCN,seqs=SEQS,pages_seen=0,pages_scanned=0,issues=[],completed=False,detector='v7 shiftscan (frozen) + v7.1 (R_MIN 0.5, tuned on 1875 control)')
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
    PIDX[0]+=1
    if (PIDX[0]-1)%NSH!=SHARD: continue
    if time.time()-T0>BUDGET: break
    t=tf.extractfile(m).read().decode('utf-8','ignore'); stats['pages_scanned']+=1; stats['issues'].append(issue)
    if MODE=='personals':
        for h in PS.scan_a2(t):
            h.update(batch=name,lccn=lccn,issue=issue,seq=seq,path=m.name); cf.write(json.dumps(h)+'\n'); cf.flush()
        continue
    P71=dict(F.S.P,R_MIN=0.5)
    for ver,P in ((('v7.1',P71),) if MODE=='v71only' else (('v7',F.S.P),('v7.1',P71))):
        for h in F.scan(t,P):
            i=t.find(h['text'].split()[0]); ctx=t[max(0,i-800):i+len(h['text'])+800] if i>=0 else ''
            h.update(ver=ver,batch=name,lccn=lccn,issue=issue,seq=seq,path=m.name,context=ctx); cf.write(json.dumps(h)+'\n'); cf.flush()
else:
    stats['completed']=True
stats['seconds']=time.time()-T0; stats['n_issues']=len(set(stats['issues'])); stats['date_range']=[min(stats['issues']),max(stats['issues'])] if stats['issues'] else None
del stats['issues']; json.dump(stats,open(f'{out}/stats.json','w'),indent=1)
print(json.dumps(stats))
