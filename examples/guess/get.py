"""get.py: S&P 500 names and 11 years of daily closes (split adjusted) from Yahoo's public chart page -> px/TICKER.json, names.json"""
import csv,io,json,time,urllib.request as u
from pathlib import Path
H=Path(__file__).parent; g=lambda x:u.urlopen(u.Request(x,headers={'User-Agent':'Mozilla/5.0'}),timeout=30).read()
L=[(r['Symbol'].replace('.','-'),r['Security']) for r in csv.DictReader(io.StringIO(g('https://raw.githubusercontent.com/datasets/s-and-p-500-companies/main/data/constituents.csv').decode()))]
json.dump(dict(L),open(H/'names.json','w')); bad=[]; (H/'px').mkdir(exist_ok=True)
for s,_ in L+[('^GSPC','S&P 500'),('BTC-USD','Bitcoin')]:
    f=H/f'px/{s}.json'
    if f.exists(): continue
    try:
        r=json.loads(g(f'https://query1.finance.yahoo.com/v8/finance/chart/{s.replace("^","%5E")}?period1=1451606400&period2=1798502400&interval=1d'))['chart']['result'][0]
        json.dump([[time.strftime('%Y-%m-%d',time.gmtime(t+r['meta'].get('gmtoffset',0))),round(c,4)] for t,c in zip(r['timestamp'],r['indicators']['quote'][0]['close']) if c],open(f,'w'))
    except Exception as e: bad.append((s,str(e)[:40]))
    time.sleep(.12)
print(len(L),'names',len(list((H/'px').glob('*.json'))),'files bad',bad[:12],len(bad))
