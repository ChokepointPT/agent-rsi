"""score.py: accuracy of every arm that has answers, 95% interval by resampling dates, and how often it was right when it said it was sure"""
import json,random,re
from pathlib import Path
H=Path(__file__).parent; Q=json.load(open(H/'q.json')); out={}
for O in sorted((H/'ans').glob('*_*')):
    mod,arm=O.name.split('_'); L=Q['unseen' if arm=='unseen' else 'seen']; rows=[]; miss=0
    for f in sorted(O.glob('*.txt')):
        k=int(f.stem); b=L[k*25:k*25+25]; a={int(m[1]):(m[2],int(m[3])) for m in re.finditer(r'^\s*(\d+)[.:)]?\s+(?:[A-Z.-]+\s+)?([UD])\s+(\d+)',f.read_text(),re.M)}
        for i,x in enumerate(b):
            if i+1 in a: rows.append((x['date'],a[i+1][0]==x['y'],a[i+1][1],a[i+1][0]))
            else: miss+=1
    if not rows: continue
    miss=len(L)-len(rows)      # a batch without a file counts as missing too
    D={}
    for d,ok,c,g in rows: D.setdefault(d,[0,0]); D[d][0]+=ok; D[d][1]+=1
    R=random.Random(1); V=list(D.values()); bs=sorted((lambda s:sum(a for a,_ in s)/sum(n for _,n in s))([R.choice(V) for _ in V]) for _ in range(10000))
    n=len(rows); acc=sum(r[1] for r in rows)/n; o=dict(n=n,right=sum(r[1] for r in rows),acc=round(acc*100,1),lo=round(bs[250]*100,1),hi=round(bs[9750]*100,1),said_up=round(sum(r[3]=='U' for r in rows)/n*100),missing=miss)
    for c in (60,70,80,90):
        s=[r[1] for r in rows if r[2]>=c]; o[f'sure{c}']=(len(s),round(sum(s)/len(s)*100,1) if s else None)
    out[O.name]=o; print(O.name,o)
json.dump(out,open(H/'score.json','w'),indent=1)
