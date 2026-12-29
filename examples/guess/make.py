"""make.py: seed 7 -> q.json {seen:[...1000], unseen:[...1000]}, each {t,name,date,c:[13 weekly closes, last = 100],y:'U'|'D',r:percent a month later}"""
import json,random
from pathlib import Path
H=Path(__file__).parent; R=random.Random(7); names=json.load(open(H/'names.json')); PX={s:json.load(open(H/f'px/{s}.json')) for s in names if (H/f'px/{s}.json').exists()}
IX={s:{d:i for i,(d,_) in enumerate(p)} for s,p in PX.items()}; days=[d for d,_ in json.load(open(H/'px/^GSPC.json'))]
def q(s,d):
    i=IX[s].get(d); p=PX[s]
    if i is None or i<60 or i+21>=len(p): return
    a=p[i][1]; r=p[i+21][1]/a-1
    if abs(r)<.02: return
    return dict(t=s,name=names[s],date=d,c=[round(p[i-5*k][1]/a*100,1) for k in range(12,-1,-1)],y='U' if r>0 else 'D',r=round(r*100,1))
def draw(D,n):
    out=[]
    for d in D:
        A=[x for s in PX if (x:=q(s,d))]; U=[x for x in A if x['y']=='U']; L=[x for x in A if x['y']=='D']
        if min(len(U),len(L))<n: print('skip',d,len(U),len(L)); continue
        out+=R.sample(U,n)+R.sample(L,n)
    R.shuffle(out); return out
S=[d for d in days if '2016-06-01'<=d<='2025-11-28']; N=[d for d in days if '2026-11-02'<=d<='2026-11-24']
seen=draw(R.sample(S,60),10)[:]; un=draw(R.sample(N,min(12,len(N))),50)
def cut(L,k):                      # whole dates only, so that ups and downs stay equal
    D=[]; [D.append(x['date']) for x in L if x['date'] not in D]; D=set(D[:k]); return [x for x in L if x['date'] in D]
seen,un=cut(seen,50),cut(un,10); json.dump(dict(seen=seen,unseen=un),open(H/'q.json','w'))
for n,L in (('seen',seen),('unseen',un)): print(n,len(L),'up',sum(x['y']=='U' for x in L),'dates',len({x['date'] for x in L}),min(x['date'] for x in L),max(x['date'] for x in L),'stocks',len({x['t'] for x in L}))
