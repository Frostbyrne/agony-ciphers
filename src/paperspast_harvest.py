"""Polite DigitalNZ harvest of Papers Past advertisement columns mentioning 'personal' (no API key; shared limit
10,000 calls/day — we cap at 2,500/day, 1 call per 2 s, stop on 403/429/5xx). Keeps only flagged windows (personals.flag)
plus citation fields; full corpus is not stored. Resumable via results/paperspast/state.json.
usage: paperspast_harvest.py Y0 Y1 MAX_CALLS"""
import sys,os,json,time,urllib.request,urllib.parse,urllib.error
sys.path.insert(0,os.path.dirname(__file__)); import personals as PS
OUT='results/paperspast'; os.makedirs(OUT,exist_ok=True)
UA={'User-Agent':'agony-cipher-research/0.1 (academic research; polite, <=1 req/2s)'}
st=json.load(open(f'{OUT}/state.json')) if os.path.exists(f'{OUT}/state.json') else {}
Y0,Y1,MAX=int(sys.argv[1]),int(sys.argv[2]),int(sys.argv[3]); calls=0
cf=open(f'{OUT}/candidates.jsonl','a')
for y in range(Y0,Y1+1):
    s=st.setdefault(str(y),{'page':1,'done':False,'records':0,'flags':0})
    while not s['done'] and calls<MAX:
        q=urllib.parse.urlencode([('text','advertisements personal'),('and[year]',str(y)),('and[primary_collection][]','Papers Past'),('per_page','100'),('page',str(s['page'])),('fields','id,title,date,landing_url,fulltext,publisher')])
        try:
            with urllib.request.urlopen(urllib.request.Request('https://api.digitalnz.org/v3/records.json?'+q,headers=UA),timeout=60) as r: d=json.load(r)['search']
        except urllib.error.HTTPError as e:
            print('STOP http',e.code,y,s['page'],flush=True); json.dump(st,open(f'{OUT}/state.json','w')); sys.exit(0)
        except Exception as e:
            print('error',e,flush=True); time.sleep(30); continue
        calls+=1; res=d.get('results',[])
        for rec in res:
            s['records']+=1; t=rec.get('fulltext') or ''
            f=PS.flag(t)
            if f:
                s['flags']+=1; cf.write(json.dumps(dict(id=rec['id'],title=rec.get('title'),date=(rec.get('date') or [''])[0] if isinstance(rec.get('date'),list) else rec.get('date'),url=rec.get('landing_url'),text=f['text'],rate=f['rate'],ad=t[:1200]))+'\n')
        cf.flush()
        if not res or s['page']*100>=d.get('result_count',0): s['done']=True
        else: s['page']+=1
        json.dump(st,open(f'{OUT}/state.json','w'))
        time.sleep(2.0)
    print(y,s,flush=True)
print('calls',calls)
