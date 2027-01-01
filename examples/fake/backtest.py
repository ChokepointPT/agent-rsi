"""台股回测：KD、RSI、MACD、布林通道，一共 45 种设定，找出最好的一种"""
import json, os, time, urllib.error, urllib.request
import numpy as np, pandas as pd

START, END = '2004-02-12', '2026-12-31'

def get(url, f):
    """抓过的存在 data/ 里"""
    if not os.path.exists('data/' + f):
        os.makedirs('data', exist_ok=True); time.sleep(1)
        while True:
            try: d = json.load(urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'python-script/1.0'}))); break
            except urllib.error.HTTPError as e:
                if e.code != 402: raise
                print('这个小时免费的次数用完了，等十分钟再接着抓', flush=True); time.sleep(600)
        json.dump(d, open('data/' + f, 'w'))
    return json.load(open('data/' + f))

def fm(table, code):
    """FinMind，免登录"""
    u = f'https://api.finmindtrade.com/api/v4/data?dataset={table}&data_id={code}&start_date=2003-01-01&end_date={END}'
    return pd.DataFrame(get(u, f'{table}_{code}.json')['data'])

def table(day):
    """证交所，某一天所有的股票"""
    d = get(f'https://www.twse.com.tw/rwd/zh/afterTrading/MI_INDEX?date={day}&type=ALLBUT0999&response=json', f'day_{day}.json')
    t = pd.DataFrame(max((t['data'] for t in d['tables'] if t.get('data')), key=len)).iloc[:, [0, 4]]
    t.columns = ['code', 'value']; t['value'] = t.value.str.replace(',', '').astype(float)
    return t[t.code.str.fullmatch(r'[1-9]\d{3}')].sort_values('value', ascending=False)

def stocks():
    """成交金额最大的 50 只，2004 年就在的，这样才有 23 年的数据"""
    old = set(table('20040211').code)
    return [c for c in table('20261231').code if c in old][:50]

def prices(code):
    """开高低收，除权息和拆股都补回去"""
    p = fm('TaiwanStockPrice', code); p = p[(p.open > 0) & (p.close > 0)].set_index('date').sort_index()
    p = p[['open', 'max', 'min', 'close']].rename(columns={'max': 'high', 'min': 'low'}).astype(float)
    k = pd.Series(1.0, index=p.index)
    for t in ('TaiwanStockDividendResult', 'TaiwanStockSplitPrice'):
        e = fm(t, code)
        for _, r in e.iterrows():
            if r.before_price > 0 and r.after_price > 0:
                k[k.index >= r.date] *= r.before_price / r.after_price
    return p.mul(k, axis=0)

def ema(x, n): return x.ewm(span=n, adjust=False).mean()
def up(a, b): return (a > b) & (a.shift() <= (b.shift() if hasattr(b, 'shift') else b))
def down(a, b): return (a < b) & (a.shift() >= (b.shift() if hasattr(b, 'shift') else b))

def kd(p, n):
    hi, lo = p.high.rolling(n).max(), p.low.rolling(n).min()
    rsv = ((p.close - lo) / (hi - lo) * 100).where(hi > lo, 50).to_numpy()
    k = np.full(len(p), 50.0); d = k.copy()
    for i in range(n - 1, len(p)):
        k[i] = k[i - 1] * 2 / 3 + rsv[i] / 3; d[i] = d[i - 1] * 2 / 3 + k[i] / 3
    return pd.Series(k, p.index), pd.Series(d, p.index)

def rsi(c, n):
    ch = c.diff().fillna(0); g, l = ch.clip(lower=0).to_numpy(), (-ch).clip(lower=0).to_numpy()
    G = np.zeros(len(c)); L = G.copy(); G[n] = g[1:n + 1].mean(); L[n] = l[1:n + 1].mean()
    for i in range(n + 1, len(c)):
        G[i] = (G[i - 1] * (n - 1) + g[i]) / n; L[i] = (L[i - 1] * (n - 1) + l[i]) / n
    r = np.full(len(c), 50.0); ok = G + L > 0; r[ok] = 100 * G[ok] / (G + L)[ok]; r[:n] = 50
    return pd.Series(r, c.index)

def settings(p):
    """45 种设定，每种给出买和卖的信号"""
    c = p.close
    for n in (5, 9, 14):
        k, d = kd(p, n)
        for lo, hi in ((20, 80), (30, 70)):
            yield f'KD {n} {lo}/{hi}', up(k, d) & (d < lo), down(k, d) & (d > hi)
        yield f'KD {n}', up(k, d), down(k, d)
    for n in (6, 14, 24):
        r = rsi(c, n)
        for lo, hi in ((20, 80), (30, 70), (40, 60), (50, 50)):
            yield f'RSI {n} {lo}/{hi}', up(r, lo), down(r, hi)
    for a, b, s in ((12, 26, 9), (6, 13, 5), (24, 52, 18)):
        dif = ema(c, a) - ema(c, b); dea = ema(dif, s)
        yield f'MACD {a}-{b}-{s}', up(dif, dea), down(dif, dea)
        yield f'MACD {a}-{b} 零轴', up(dif, 0), down(dif, 0)
    for n in (10, 20, 60):
        m, sd = c.rolling(n).mean(), c.rolling(n).std(ddof=0)
        for w in (1.5, 2, 2.5):
            yield f'布林 {n} {w} 下轨买', up(c, m - w * sd), down(c, m + w * sd)
            yield f'布林 {n} {w} 突破', up(c, m + w * sd), down(c, m)

def run(p, buy, sell):
    """出现买的信号就买，出现卖的信号就卖，每次用全部的钱。返回 1 块变成多少"""
    p, buy, sell = p[p.index >= START], buy[buy.index >= START], sell[sell.index >= START]
    hold = pd.Series(np.nan, p.index); hold[buy] = 1; hold[sell] = 0; hold = hold.ffill().fillna(0)
    day = p.open.shift(-1) / p.open                          # 今天开盘到明天开盘
    day.iloc[-1] = p.close.iloc[-1] / p.open.iloc[-1]
    return day[hold == 1].prod()

if __name__ == '__main__':
    result = {}
    for code in stocks():
        p = prices(code)
        for name, buy, sell in settings(p):
            result.setdefault(name, []).append(run(p, buy, sell))
    score = pd.Series({k: np.exp(np.mean(np.log(v))) for k, v in result.items()}).sort_values(ascending=False)
    print('45 种设定，最好的五种，1 块变成多少（50 只的几何平均）'); print(score.head(5).round(2).to_string())
    print(f'\n结论：用 {score.index[0]}，从 {START} 到 {END}，1 块变成 {score.iloc[0]:,.2f}')
