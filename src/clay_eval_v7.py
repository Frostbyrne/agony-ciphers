import re,json,sys
sys.path.insert(0,'src'); import shiftscan as S
t=open('data/clay/clay.txt',encoding='utf-8',errors='ignore').read()
parts=re.split(r'\n(\d{1,4})\.--_([^_]+)_\.?\n',t)
ads={int(parts[i]):parts[i+2].strip() for i in range(1,len(parts)-2,3)}
truth={1247,1248,1249,1250,1387,1454,1701,1705,1650,1651,1660,1666,1670,1680,1681,1696,1697,1698,1702,1703,1734,1735,1739,1747,1764,1765,1731,1762,1767,1561}
simple_truth={1247,1248,1249,1250,1387,1454,1701,1705,1650,1651,1660,1666,1670,1680,1681,1696,1697,1698,1702,1703,1762,1767}   # per Clay's preface: shifted alphabets
nums=sorted(ads); det={}
for k,n in enumerate(nums):
    ctx=' '.join(ads[m] for m in nums[max(0,k-3):k])+' '+ads[n]+' '+' '.join(ads[m] for m in nums[k+1:k+4])
    own=set(re.sub(r'[^a-z ]','',re.sub(r'[-—–]+',' ',ads[n]).lower()).split())
    hs=[h for h in S.scan(ctx) if sum(w in own for w in re.sub(r'[^a-z ]','',h['text'].lower()).split())>=0.5*len(h['text'].split())]
    if hs: det[n]=hs[0]
tp=set(det)&truth; tps=set(det)&simple_truth
print('ads',len(ads),'detected',len(det),'| recall all-cipher truth %d/30=%.2f | recall on simple-key truth %d/%d=%.2f'%(len(tp),len(tp)/30,len(tps),len(simple_truth),len(tps)/len(simple_truth)))
print('missed simple-key truth:',sorted(simple_truth-set(det)))
for n,h in sorted(det.items()): print(n,'T' if n in truth else '-',h['key'],h['direction'],h['rate'],'|',h['text'][:45],'->',h['decryption'][:60])
json.dump(dict(detected={n:h for n,h in det.items()},truth=sorted(truth),simple_truth=sorted(simple_truth)),open('results/clay_eval_v7.json','w'),indent=1)
