"""get.py: S&P 500 names and 11 years of daily closes (divided by splits) -> px/TICKER.json, names.json
Shares and the index: FinMind's open data, no login, about 300 questions an hour, so the 504 files take a good hour. Stop it when you like, the next run goes on.
Bitcoin: Bitstamp's public daily candles. Both allow programs."""
import csv,io,json,sys,time,urllib.error,urllib.parse as q,urllib.request as u
from pathlib import Path
H=Path(__file__).parent; g=lambda x:u.urlopen(u.Request(x,headers={'User-Agent':'python-script/1.0'}),timeout=60).read()
L=[(r['Symbol'].replace('.','-'),r['Security']) for r in csv.DictReader(io.StringIO(g('https://raw.githubusercontent.com/datasets/s-and-p-500-companies/main/data/constituents.csv').decode()))]
json.dump(dict(L),open(H/'names.json','w')); bad=[]; (H/'px').mkdir(exist_ok=True); A,Z='2016-01-01','2026-12-28'
def share(s):
    while True:
        try: return [[r['date'],r['Close']] for r in json.loads(g('https://api.finmindtrade.com/api/v4/data?'+q.urlencode(dict(dataset='USStockPrice',data_id=s,start_date=A,end_date=Z))))['data'] if r['Close']]
        except urllib.error.HTTPError as e:
            if e.code!=402: raise
            print('the hour is used up, waiting',s,file=sys.stderr); time.sleep(300)
def bitcoin():
    out,t=[],1451606400
    while True:
        R=json.loads(g(f'https://www.bitstamp.net/api/v2/ohlc/btcusd/?step=86400&limit=1000&start={t}'))['data']['ohlc']
        out+=[[time.strftime('%Y-%m-%d',time.gmtime(int(r['timestamp']))),float(r['close'])] for r in R]
        if len(R)<1000: return [r for r in out if r[0]<=Z]
        t=int(R[-1]['timestamp'])+86400
for s,_ in [('^GSPC','S&P 500'),('BTC-USD','Bitcoin')]+L:
    f=H/f'px/{s}.json'
    if f.exists(): continue
    try: json.dump(bitcoin() if s=='BTC-USD' else share(s),open(f,'w'))
    except Exception as e: f.unlink(missing_ok=True); bad.append((s,str(e)[:40]))
    time.sleep(.12)
print(len(L),'names',len(list((H/'px').glob('*.json'))),'files bad',bad[:12],len(bad))
