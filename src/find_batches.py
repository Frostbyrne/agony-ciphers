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
        m=json.loads(urllib.request.urlopen(urllib.request.Request(f'https://chroniclingamerica.loc.gov/data/ocr/metadata/{n}.tar.bz2.json',headers=UA),timeout=60).read())
        if lccn in m.get('lccns',[]): found[n]=dict(size=m.get('size'),pages=m.get('page_count'),lccns=m.get('lccns')); print('FOUND',n,m.get('size'),m.get('page_count'),flush=True)
    except Exception as e: print('err',n,e,flush=True)
    time.sleep(1.0)
json.dump(found,open('found_batches.json','w'),indent=1)
