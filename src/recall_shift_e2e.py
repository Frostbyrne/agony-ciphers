import sys,os,json
from concurrent.futures import ProcessPoolExecutor
sys.path.insert(0,os.path.dirname(__file__)); import recall_pipeline as R, shiftscan_fast as F, verify_batch as V
P71=dict(F.S.P,R_MIN=0.5)
def run(i):
    page,ct,msg=R.make('simple',100+i); w=ct.split()
    hs=[h for h in F.scan(page,P71) if any(x in h['text'] for x in (w[0],w[-1],w[len(w)//2]))]
    if not hs: return dict(i=i,n=len(msg),stage='not_detected')
    for h in hs:
        r=V.one(dict(text=h['text'],issue='synth',seq=0,pre_rate=h['rate']))
        if r['passed']:
            acc=sum(x in msg for x in r['plaintext'].split())/len(msg)
            return dict(i=i,n=len(msg),stage='verified' if acc>=0.5 else 'verified_wrong',acc=round(acc,2))
    return dict(i=i,n=len(msg),stage='failed_verify',why=r['stage'],rate=r.get('word_rate'))
if __name__=='__main__':
    out=[]
    with ProcessPoolExecutor(2) as ex:
        for r in ex.map(run,range(int(sys.argv[1]) if len(sys.argv)>1 else 20)): out.append(r); print(r,flush=True)
    json.dump(out,open('results/recall_shift_e2e.json','w'),indent=1)
