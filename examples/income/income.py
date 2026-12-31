"""python3 income.py [FUND INDEX START]   does a monthly income fund beat the plain index it is built on?
Puts 10,000 into both on the same day. Three questions:
 1 reinvest  every payout goes back in, on the day it is paid (ex date), both funds
 2 spend     take the fund's payouts as cash. What is the fund worth now, and how much cash came out
 3 same cash sell the same cash out of the index fund on the same days. What is left there
Prices and payouts: Yahoo's public chart page. No tax, no trading cost."""
import datetime as D,json,sys,time,urllib.request as u
END='2026-12-29'
FIX={('0050.TW','2014-10-24'):1.55/4}      # Yahoo: 0050 split 4 for 1 in June 2025, prices from 2014-01-02 on are divided by 4, this one payout and every price before that day are not
DROP={('0050.TW','2022-08-02')}      # Yahoo lists a payout that day (0.0575 per share of today). The exchange's own list of ex dates (twse.com.tw, TWT49U) has none
def get(t,a):
    e=lambda s:int(D.datetime.fromisoformat(s).replace(tzinfo=D.timezone.utc).timestamp())
    r=json.load(u.urlopen(u.Request(f'https://query1.finance.yahoo.com/v8/finance/chart/{t}?period1={e(a)}&period2={e(END)+86400}&interval=1d&events=div,splits',headers={'User-Agent':'Mozilla/5.0'}),timeout=30))['chart']['result'][0]
    g=r['meta']['gmtoffset']; day=lambda x:time.strftime('%Y-%m-%d',time.gmtime(x+g)); q=r['indicators']['quote'][0]['close']; j=r['indicators']['adjclose'][0]['adjclose']
    PX={day(t):(c,a) for t,c,a in zip(r['timestamp'],q,j) if c}; k=sorted(PX); bad=[(a,b,PX[a][0],PX[b][0]) for a,b in zip(k,k[1:]) if abs(PX[b][0]/PX[a][0]-1)>.3]
    if bad: sys.exit(f'{t}: the price jumps {bad}. A split that was not adjusted? Start after it.')
    return PX,{day(x['date']):FIX.get((t,day(x['date'])),x['amount']) for x in r.get('events',{}).get('dividends',{}).values() if (t,day(x['date'])) not in DROP}
def run(f,i,a):
    F,fd=get(f,a); I,idv=get(i,a); days=sorted(set(F)&set(I)); d0=days[0]; days=[d for d in days if d<=END]; fr=fs=1e4/F[d0][0]; ir=ik=1e4/I[d0][0]; cash=0; S=[]; miss=[d for d in {**fd,**idv} if d>d0 and d not in days and d<=END]
    for d in days:
        if d>d0:
            if d in idv: ir*=1+idv[d]/I[d][0]; ik*=1+idv[d]/I[d][0]
            if d in fd: fr*=1+fd[d]/F[d][0]; p=fs*fd[d]; cash+=p; ik-=p/I[d][0]
        S.append((d,round(fr*F[d][0]),round(ir*I[d][0]),round(fs*F[d][0]),round(cash),round(ik*I[d][0])))
    y=(D.date.fromisoformat(days[-1])-D.date.fromisoformat(d0)).days/365.25; l=S[-1]; an=lambda v:round(((v/1e4)**(1/y)-1)*100,1)
    assert not miss,miss
    return dict(fund=f,index=i,start=d0,end=days[-1],years=round(y,1),reinvest=[l[1],l[2]],yearly=[an(l[1]),an(l[2])],check_adjclose=[round(X[days[-1]][1]/X[d0][1]*1e4) for X in (F,I)],spend=dict(fund_left=l[3],cash_out=l[4],index_left=l[5]),payouts=sum(1 for d in fd if d>d0),payout_days_without_price=miss,series=S)
if __name__=='__main__':
    P=[tuple(sys.argv[1:4])] if len(sys.argv)>3 else [('QYLD','QQQ','2013-12-31'),('XYLD','SPY','2013-12-31'),('JEPI','SPY','2020-06-01'),('JEPQ','QQQ','2022-05-04'),('0056.TW','0050.TW','2014-01-02')]
    R=[run(*p) for p in P]; json.dump(R,open('income.json','w'))
    for r in R: print({k:v for k,v in r.items() if k!='series'})
