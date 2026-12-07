"""List Chronicling America bulk-OCR batches whose metadata includes a given LCCN (polite: ~1 request/s)."""
import re,json,sys,time,urllib.request
UA={'User-Agent':'agony-cipher-research/0.1 (academic research; bulk data)'}
lccn=sys.argv[1]; prefix=sys.argv[2] if len(sys.argv)>2 else ''
idx=urllib.request.urlopen(urllib.request.Request('https://chroniclingamerica.loc.gov/data/ocr/',headers=UA),timeout=120).read().decode()
names=sorted(set(re.findall(r'href="([^"/]+)\.tar\.bz2"',idx)))
names=[n for n in names if n.startswith(prefix)]
print('batches',len(names),flush=True); found={}
for n in names:
    try:
        m=json.loads(urllib.request.urlopen(urllib.request.Request(f'https://chroniclingamerica.loc.gov/batches/{n.removesuffix('.tar.bz2')}.json',headers=UA),timeout=60).read())
        ls=[a.get('url','').rstrip('/').split('/')[-1].replace('.json','') for a in m.get('lccns',[])] if m.get('lccns') and isinstance(m['lccns'][0],dict) else m.get('lccns',[])
        if lccn in ls: found[n]=dict(pages=m.get('page_count'),lccns=ls); print('FOUND',n,m.get('page_count'),flush=True)
    except Exception as e:
        print('err',n,e,flush=True)
        if '503' in str(e) or '429' in str(e) or '403' in str(e): break
    time.sleep(1.0)
json.dump(found,open('found_batches.json','w'),indent=1)
