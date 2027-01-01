"""python3 income.py [FUND INDEX START]   does a monthly income fund beat the plain index it is built on?
Puts 10,000 into both on the same day. Three questions:
 1 reinvest  every payout goes back in, on the day it is paid (ex date), both funds
 2 spend     take the fund's payouts as cash. What is the fund worth now, and how much cash came out
 3 same cash sell the same cash out of the index fund on the same days. What is left there
Prices: FinMind's open data, which allows programs and needs no login. Taiwan: payouts are the exchange's own numbers, and so are splits.
US: the payouts are worked out from the adjusted close, which has two decimals, so a single payout can be some per cent off, the sum is not.
No tax, no trading cost."""
import datetime as D,json,sys,urllib.parse as q,urllib.request as u
END='2026-12-29'
def ask(ds,t,a):
    url='https://api.finmindtrade.com/api/v4/data?'+q.urlencode(dict(dataset=ds,data_id=t,start_date=a,end_date=END))
    return json.load(u.urlopen(u.Request(url,headers={'User-Agent':'python-script/1.0'}),timeout=60))['data']
def us(t,a):
    R=[(r['date'],r['Close'],r['Adj_Close']) for r in ask('USStockPrice',t,a) if r['Close'] and r['Adj_Close']]; PX={d:(c,j) for d,c,j in R}; pay={}
    for (_,c0,j0),(d,c,j) in zip(R,R[1:]):
        drop=1-(j0/c0)/(j/c)                     # a payout makes the older adjusted prices smaller
        if drop>.0051*(1/j0+1/j+1/c0+1/c): pay[d]=drop*c0      # less than that, two decimals can do by themselves
    return PX,pay
def tw(t,a):
    R=[(r['date'],r['close']) for r in ask('TaiwanStockPrice',t,a) if r['close']]; cut={r['date']:r['before_price']/r['after_price'] for r in ask('TaiwanStockSplitPrice',t,a)}
    k=lambda d:__import__('math').prod(f for s,f in cut.items() if s>d); paid={r['date']:(r['before_price']-r['after_price'])/k(r['date']) for r in ask('TaiwanStockDividendResult',t,a)}
    return {d:(c/k(d),None) for d,c in R},{d:p for d,p in paid.items() if d<=END}
def get(t,a):
    PX,pay=(tw(t[:-3],a) if t.endswith('.TW') else us(t,a)); k=sorted(PX); bad=[(x,y,PX[x][0],PX[y][0]) for x,y in zip(k,k[1:]) if abs(PX[y][0]/PX[x][0]-1)>.3]
    if bad: sys.exit(f'{t}: the price jumps {bad}. A split that was not adjusted? Start after it.')
    return PX,pay
def run(f,i,a):
    F,fd=get(f,a); I,idv=get(i,a); days=sorted(set(F)&set(I)); d0=days[0]; fr=fs=1e4/F[d0][0]; ir=ik=1e4/I[d0][0]; cash=0; S=[]; miss=[d for d in {**fd,**idv} if d>d0 and d not in days]
    for d in days:
        if d>d0:
            if d in idv: ir*=1+idv[d]/I[d][0]; ik*=1+idv[d]/I[d][0]
            if d in fd: fr*=1+fd[d]/F[d][0]; p=fs*fd[d]; cash+=p; ik-=p/I[d][0]
        S.append((d,round(fr*F[d][0]),round(ir*I[d][0]),round(fs*F[d][0]),round(cash),round(ik*I[d][0])))
    y=(D.date.fromisoformat(days[-1])-D.date.fromisoformat(d0)).days/365.25; l=S[-1]; an=lambda v:round(((v/1e4)**(1/y)-1)*100,1)
    assert not miss,miss
    return dict(fund=f,index=i,start=d0,end=days[-1],years=round(y,1),reinvest=[l[1],l[2]],yearly=[an(l[1]),an(l[2])],check_adjclose=[round(X[days[-1]][1]/X[d0][1]*1e4) if X[d0][1] else None for X in (F,I)],spend=dict(fund_left=l[3],cash_out=l[4],index_left=l[5]),payouts=sum(1 for d in fd if d>d0),series=S)
if __name__=='__main__':
    P=[tuple(sys.argv[1:4])] if len(sys.argv)>3 else [('QYLD','QQQ','2013-12-31'),('XYLD','SPY','2013-12-31'),('JEPI','SPY','2020-06-01'),('JEPQ','QQQ','2022-05-04'),('0056.TW','0050.TW','2014-01-02')]
    R=[run(*p) for p in P]; json.dump(R,open('income.json','w'))
    for r in R: print({k:v for k,v in r.items() if k!='series'})
