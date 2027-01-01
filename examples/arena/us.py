"""Daily prices of US shares from FinMind's open data: no login, about 300 questions an hour. Open and close are divided by splits, the adjusted close also by payouts.
  from us import day        day('AAPL','2026-07-01') -> [[date, open, close, adjusted close], ...]   the S&P 500 index is ^GSPC, Berkshire is BRK-B
  python3 us.py TICKER... [--from DATE]
Answers are kept in the folder us for the running day. When the hour is used up it waits."""
import json,sys,time,urllib.error,urllib.parse as q,urllib.request as u
from pathlib import Path
H=Path(__file__).parent/'us'; A={'User-Agent':'python-script/1.0'}
def ask(t,a):
    url='https://api.finmindtrade.com/api/v4/data?'+q.urlencode(dict(dataset='USStockPrice',data_id=t,start_date=a)); end=time.time()+3900
    for k in range(200):
        try: d=json.load(u.urlopen(u.Request(url,headers=A),timeout=60)); c=d.get('status')
        except urllib.error.HTTPError as e: d={}; c=e.code
        except Exception: d={}; c=0
        if c==200: return [[r['date'],r['Open'],r['Close'],r['Adj_Close']] for r in d['data'] if r['Close']]
        if c==402 and time.time()<end: print('hour used up, waiting',file=sys.stderr) if k==0 else None; time.sleep(60); continue
        if k>=4: break
        time.sleep(3+5*k)
    raise RuntimeError(f'{t}: no answer ({c})')
def day(t,a,fresh=False):
    H.mkdir(exist_ok=True); f=H/(t.replace('^','_')+'.json')
    if f.exists() and not fresh:
        d=json.loads(f.read_text())
        if d['asked']==time.strftime('%Y-%m-%d') and d['from']<=a: return [r for r in d['rows'] if r[0]>=a]
    rows=ask(t,a); f.write_text(json.dumps({'asked':time.strftime('%Y-%m-%d'),'from':a,'rows':rows})); return rows
if __name__=='__main__':
    V=sys.argv[1:]; a='2026-07-01'
    if '--from' in V: i=V.index('--from'); a=V[i+1]; del V[i:i+2]
    for t in V: r=day(t,a); print(t,len(r),r[0] if r else None,r[-1] if r else None)
