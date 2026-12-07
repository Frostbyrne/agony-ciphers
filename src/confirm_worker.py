"""Process new detector candidates with the pre-registered confirmation procedure; idempotent; loops until the scan ends."""
import json,time,os,sys
sys.path.insert(0,'src'); import confirm as C
seen=set()
if os.path.exists('results/confirmed.jsonl'):
    for l in open('results/confirmed.jsonl'): seen.add(json.loads(l)['key'])
while True:
    new=0
    if os.path.exists('results/candidates.jsonl'):
        for l in open('results/candidates.jsonl'):
            c=json.loads(l); key=c['id']+'|'+c['text'][:60]
            if key in seen: continue
            r=C.confirm(c['text'],n_controls=20)
            out=dict(key=key,id=c['id'],date=c['date'],title=c['title'],url=c.get('url'),text=c['text'],**{k:v for k,v in r.items() if k!='key'})
            open('results/confirmed.jsonl','a').write(json.dumps(out)+'\n'); seen.add(key); new+=1
            if r.get('solved'): print('SOLVED',c['date'],r.get('method'),r['decryption'][:100],flush=True)
    scan_alive=os.path.exists('/proc/%s'%open('/tmp/scan1.pid').read().strip())
    if not scan_alive and new==0: break
    time.sleep(120)
print('worker done')
