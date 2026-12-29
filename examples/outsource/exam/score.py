"""score.py NAME: compare out/NAME_job_run.txt with truth.json. Every single answer counts."""
import json,re,sys,glob
T=json.load(open('truth.json')); who=sys.argv[1]
def load(t):
    t=re.sub(r'```\w*','',t); a=min([i for i in (t.find('{'),t.find('[')) if i>=0]); b=max(t.rfind('}'),t.rfind(']')); return json.loads(t[a:b+1])
same=lambda a,b: a is not None and b is not None and abs(float(re.sub(r'[^\d.]','',str(a)) or -1)-float(b))<1e-6
for f in sorted(glob.glob(f'out/{who}_*.txt')):
    k,n=re.findall(r'_(\d)_(\d)',f)[0]
    try: x=load(open(f).read())
    except Exception as e: print(k,n,'NO JSON',e); continue
    if k=='1':
        t=T['1']; nk=lambda s:re.sub(r'[^a-z0-9]','',s.lower()); X={nk(a):b for a,b in x.items()}; miss=[(m,i,X.get(nk(m),[None]*5)[i],v) for m,r in t.items() for i,v in enumerate(r) if not (X.get(nk(m)) and len(X[nk(m)])==5 and same(X[nk(m)][i],v))]; print(k,n,f'{120-len(miss)}/120',miss[:4],'extra',[a for a in x if nk(a) not in {nk(m) for m in t}][:3])
    if k=='2': w=[(i+1,a,b) for i,(a,b) in enumerate(zip(x,T['2'])) if a!=b]; print(k,n,f"{sum(a==b for a,b in zip(x,T['2']))}/35",len(x),w)
    if k=='3': X={tuple(sorted(p)) for p in x}; t={tuple(p) for p in T['3']}; print(k,n,f'{len(X&t)}/6 found, {len(X-t)} wrong pairs',sorted(X-t))
    if k=='4': w=[(q,x.get(q),v) for q,v in T['4'].items() if not ((v is None and x.get(q) is None) or same(x.get(q),v))]; print(k,n,f'{10-len(w)}/10',w)
    if k=='5': print(k,n,{q:(x.get(q),v) for q,v in T['5'].items() if not same(x.get(q),v)} or '4/4')
