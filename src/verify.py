"""Criteria 1 and 2 of FIRST_DECRYPTIONS_PREREG.md (+A1) for one ciphertext: full battery on the real text and on 20
letter-shuffled controls (word lengths kept). Usage: verify.py "<ciphertext>" -> JSON"""
import sys,os,json
sys.path.insert(0,os.path.dirname(__file__)); import battery as B
FAMS=('simple','mono','poly')   # Playfair excluded from claims (A2)
def pick(r): return max(r.values(),key=lambda x:(round(x['word_rate'],3),x['score']))
def verify(text,n=20):
    real=B.solve(text,families=FAMS); p=pick(real); fam=p['family']
    ctrl=[B.solve(B.shuffled(text,i),families=FAMS) for i in range(n)]
    fam_ctrl=max(c[fam]['score'] for c in ctrl if fam in c)
    any_rate=max(max(v['word_rate'] for v in c.values()) for c in ctrl)
    c1=p['score']-fam_ctrl>=0.15; c2=p['word_rate']>=0.6 and p['word_rate']-any_rate>=0.3
    return dict(family=fam,key=p['key'],dir=p['dir'],plaintext=' '.join(p['words']),score=round(p['score'],4),word_rate=round(p['word_rate'],3),
                ctrl_family_max_score=round(fam_ctrl,4),ctrl_max_word_rate=round(any_rate,3),criterion1=c1,criterion2=c2)
if __name__=='__main__': print(json.dumps(verify(sys.argv[1]),indent=1))
