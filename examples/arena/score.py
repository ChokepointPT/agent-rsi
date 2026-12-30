"""python3 score.py [--cached]   marks every picks/DAY.json to the last close -> score.json. Prices from Yahoo's public chart page, loaded again every time. --cached takes the ones from the last run.
Buys at the open of the first trading day of the week, 0.1% of what is traded, no dividends. 1,000 monkeys: five random stocks a week, 20% each, same cost, seeds below."""
import json,random,sys,time,urllib.request as u
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
H=Path(__file__).parent; N=json.load(open(H/'names.json')); S=sorted(N); COST=.001; END='9999' if (H/'start.json').exists() else '2027-01-29'      # the contest stops here (start.json is only for dry runs)
W=sorted(p.stem for p in (H/'picks').glob('*.json') if p.stem>=(json.load(open(H/'start.json')) if (H/'start.json').exists() else '2027-01-04'))
(H/'px').mkdir(exist_ok=True)
def get(s):
    f=H/f'px/{s}.json'
    if f.exists() and '--cached' in sys.argv: return
    for k in range(4):
        try:
            r=json.loads(u.urlopen(u.Request(f'https://query1.finance.yahoo.com/v8/finance/chart/{s.replace("^","%5E")}?range=6mo&interval=1d',headers={'User-Agent':'Mozilla/5.0'}),timeout=30).read())['chart']['result'][0]; q=r['indicators']['quote'][0]
            json.dump({time.strftime('%Y-%m-%d',time.gmtime(t+r['meta'].get('gmtoffset',0))):[o,c] for t,o,c in zip(r['timestamp'],q['open'],q['close']) if o and c},open(f,'w')); return
        except Exception as e: err=e; time.sleep(2+k*4)
    f.unlink(missing_ok=True); print('no price',s,str(err)[:60])      # an old file would pass for today's price
with ThreadPoolExecutor(4) as ex: list(ex.map(get,S+['^GSPC']))
PX={s:json.load(open(H/f'px/{s}.json')) for s in S+['^GSPC'] if (H/f'px/{s}.json').exists()}; D=[d for d in sorted(PX['^GSPC']) if W and W[0]<=d<=END]
gone=[s for s in S if s not in PX]
if len(gone)>3: sys.exit(f'{len(gone)} of {len(S)} stocks have no price, run it again')
if D and D[0]!=W[0]: sys.exit(f'the index has no price for {W[0]}, run it again')
op=lambda s,d: PX[s][d][0] if d in PX[s] else PX[s][max(x for x in PX[s] if x<=d)][1]      # no trade that day: the last close
def run(book):                                   # book: {week: {ticker: share}} -> value at every close
    v,sh,out=10000.,{},[]; miss=set()
    for d in D:
        if d in book:                            # the opening: what I hold is worth v, then the new weights are bought
            v=sum(n*op(s,d) for s,n in sh.items()) if sh else v; new=book[d]; old={s:n*op(s,d)/v for s,n in sh.items()}
            v*=1-COST*sum(abs(new.get(s,0)-old.get(s,0)) for s in set(new)|set(old)); sh={s:w*v/op(s,d) for s,w in new.items()}
        out.append(round(sum(n*(PX[s].get(d) or PX[s][max(x for x in PX[s] if x<=d)])[1] for s,n in sh.items()) if sh else v,2))
    return out
first=lambda w: next((d for d in D if d>=w),None)
P={w:json.load(open(H/f'picks/{w}.json')) for w in W}; R={}
bad=[(w,a,p['ticker']) for w in W for a in P[w] if first(w) for p in P[w][a]['picks'] if first(w) not in PX.get(p['ticker'],{})]
if bad: sys.exit(f'picked, but no opening price that day: {bad}')
for a in ('chatgpt','claude','muse'):
    b={first(w):{p['ticker']:p['weight']/100 for p in P[w][a]['picks']} for w in W if a in P[w] and first(w)}
    if b: R[a]=run(b)
R['index']=[round(10000*(1-COST)*PX['^GSPC'][d][1]/PX['^GSPC'][D[0]][0],2) for d in D] if D else []
L=H/'pool.json'                                # the stocks the monkeys choose from: everything that opened on the first day. Written once, then it stays
if D and not L.exists(): L.write_text(json.dumps([s for s in S if D[0] in PX.get(s,{})]))
ok=json.loads(L.read_text()) if L.exists() else []
R['monkeys']=[run({first(w):{s:.2 for s in random.Random(f'{w}-{i}').sample(ok,5)} for w in W if first(w)}) for i in range(1000)] if D else []
json.dump(dict(days=D,weeks=W,**R),open(H/'score.json','w'))
if D:
    m=sorted(x[-1] for x in R['monkeys']); print(D[0],'to',D[-1],len(D),'days')
    for a in ('chatgpt','claude','muse','index'):
        if R.get(a): print(f"{a:8} {R[a][-1]:>10,.2f}  beats {sum(x<R[a][-1] for x in m)} of 1,000 monkeys")
    print('monkeys  worst',m[0],'middle',m[500],'best',m[-1])
