"""Find which Chronicling America bulk-OCR batches contain a title's pages in a date range, via <=12 search calls
spaced 30 s apart (well under the 20/min limit). Output results/herald_batches.json"""
import json,time,urllib.request,urllib.parse,collections,sys
UA={'User-Agent':'agony-cipher-research/0.1 (academic research; rate-limited)'}
batches=collections.defaultdict(set)
Y0,Y1,PAGES,GAP=int(sys.argv[1]),int(sys.argv[2]),int(sys.argv[3]),float(sys.argv[4])
for y,pg in [(y,p) for y in range(Y0,Y1+1) for p in range(1,PAGES+1)]:
    url=f"https://www.loc.gov/collections/chronicling-america/?fa=partof_title:the+new+york+herald&dates={y}/{y}&fo=json&c=100&at=results"
    url=f"https://www.loc.gov/collections/chronicling-america/?q=herald&fa=number_lccn:sn83030313&dates={y}/{y}&fo=json&c=100&sp={pg}&at=results"
    try:
        with urllib.request.urlopen(urllib.request.Request(url,headers=UA),timeout=90) as r: d=json.loads(r.read())
        for it in d.get('results',[]):
            b=it.get('batch'); b=b[0] if isinstance(b,list) and b else b
            if b: batches[b].add(it.get('date','')[:7])
        print(y,len(d.get('results',[])),dict((k,len(v)) for k,v in batches.items()),flush=True)
    except Exception as e:
        print(y,'error',e,flush=True)
        if any(c in str(e) for c in ('503','429','403')): break
    time.sleep(GAP)
json.dump({k:sorted(v) for k,v in batches.items()},open('herald_batches.json','w'),indent=1)
