"""Fetch OCR full text of one Chronicling America page via loc.gov (JSON API <=20/min: we sleep 3.2 s after JSON calls)."""
import json,time,urllib.request,sys
UA={'User-Agent':'agony-cipher-research/0.1 (academic research; rate-limited)'}
def _get(url,pause):
    for t in range(4):
        try:
            with urllib.request.urlopen(urllib.request.Request(url,headers=UA),timeout=60) as r: b=r.read()
            time.sleep(pause); return json.loads(b)
        except Exception as e:
            code=getattr(e,'code',None)
            if code==404: time.sleep(pause); return None
            if code in (429,503): print('throttled',code,'- pausing 61 min',flush=True); time.sleep(3660); continue
            time.sleep(30*(t+1))
    return None
def page_text(lccn,date,seq=1):
    rj=_get(f'https://www.loc.gov/resource/{lccn}/{date}/ed-1/?sp={seq}&fo=json',4.0)
    ft=((rj or {}).get('resource') or {}).get('fulltext_file')
    if not ft: return None
    tj=_get(ft,0.5)
    return next(iter(tj.values())).get('full_text','') if tj else None
if __name__=='__main__':
    t=page_text(sys.argv[1],sys.argv[2],int(sys.argv[3]) if len(sys.argv)>3 else 1); print(t if t else 'NONE')
