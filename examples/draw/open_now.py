"""open_now.py   which public share draws of Taiwan (公開申購, 股票抽籤) can be entered now or soon, and how did draws with the same price gap end?

For every open draw it shows the gap between the market price and the price of the draw, and what happened with the same gap in ten years:
how many draws, how often a winner lost money, how many people won, what one ticket was worth. This is a description, no rule that always wins:
"only draws with a gap of 5 % or more" looked great in 2026 and was better in only three of the nine years before (see README.md).
Sources: the official list of draws and the last closing prices of both exchanges (twse.com.tw, tpex.org.tw). No login, no key, no package, five questions in all.

    python3 open_now.py            open today, and the ones that open soon
    python3 open_now.py --all      also the ones whose last day is over but which are not drawn yet

Nothing here is advice. The market price can fall between your application and the day you get the shares. Check the last day again yourself."""
import json, subprocess, sys, time
from datetime import date, timedelta

# 2017 to 2026, 1,285 draws with a market price on the last day to apply: gap from, to, draws, draws in which a winner lost money,
# how often people won in % (middle value), what one ticket was really worth on average in NT$
TABLE = [(-9, 0.00, 20, 12, 100, -459),
         (0.00, 0.05, 114, 61, 11.77, -121),
         (0.05, 0.10, 150, 26, 3.67, 102),
         (0.10, 0.20, 282, 24, 1.69, 106),
         (0.20, 0.30, 233, 9, 0.84, 89),
         (0.30, 0.50, 291, 10, 0.46, 141),
         (0.50, 1.00, 153, 0, 0.33, 296),
         (1.00, 99, 42, 0, 0.23, 430)]
LIST = 'https://www.twse.com.tw/rwd/zh/announcement/publicForm?date=%d0101&response=json'
PRICES = [('https://openapi.twse.com.tw/v1/exchangeReport/STOCK_DAY_ALL', 'Code', 'ClosingPrice', '上市收盤價'),
          ('https://www.tpex.org.tw/openapi/v1/tpex_mainboard_quotes', 'SecuritiesCompanyCode', 'Close', '上櫃收盤價'),
          ('https://www.tpex.org.tw/openapi/v1/tpex_esb_latest_statistics', 'SecuritiesCompanyCode', 'LatestPrice', '興櫃最後成交價')]


def get(url):
    r = subprocess.run(['curl', '-s', '--compressed', '-m', '40', '-A', 'python-script/1.0', url], capture_output=True, text=True).stdout
    try:
        return json.loads(r)
    except ValueError:
        return {}


def day(s):                                                     # 116/01/05 is 2027-01-05
    y, m, d = s.split('/')
    return date(int(y) + 1911, int(m), int(d))


def num(s):
    try:
        return float(str(s).replace(',', ''))
    except ValueError:
        return 0.0


def draws(year):
    for r in get(LIST % year).get('data') or []:
        if '債' in r[2] or '債' in r[4]:                          # bonds are another game
            continue
        yield dict(name=r[2], code=r[3], kind=r[4], first=day(r[5]), last=day(r[6]), drawn=day(r[1]), given=day(r[11]),
                   price=num(r[10]) or num(r[9]), fixed=num(r[10]) > 0, n=int(num(r[13])), off=bool(r[17].strip()))


def market():                                                   # every share of Taiwan with its last price, in three questions
    M = {}
    for url, code, price, what in PRICES:
        for x in get(url) or []:
            if num(x[price]) > 0:
                M.setdefault(x[code], (num(x[price]), what, f"{int(x['Date'][:3]) + 1911}-{x['Date'][3:5]}-{x['Date'][5:7]}"))
        time.sleep(2)
    return M


def worth(price, now, n, chance):                               # what one ticket is worth if you sold at today's price
    v = now * n
    return chance / 100 * (v - max(20, v * .001425) - v * .003 - price * n - 50) - 20


def main():
    today = date.today()
    L = [d for y in {today.year, (today + timedelta(days=14)).year} for d in draws(y)]
    L = [d for d in L if not d['off'] and (d['last'] >= today or ('--all' in sys.argv and d['drawn'] >= today))]
    if not L:
        print('現在沒有可以抽的股票。公告： https://www.twse.com.tw/zh/announcement/public.html')
    M = market() if L else {}
    for d in sorted(L, key=lambda d: d['last']):
        now, what, when = M.get(d['code'], (None, '', ''))
        head = f"{d['name']} {d['code']}（{d['kind']}）  {d['first']:%m/%d} 到 {d['last']:%m/%d} 申購，{d['given']:%m/%d} 拿到股票"
        money = f"承銷價 {d['price']:g}{'' if d['fixed'] else '（還沒定）'}，一份 {d['n']:,} 股，要押 {d['price'] * d['n']:,.0f} 元"
        print(head + '\n  ' + money)
        if not now:
            print('  沒有市場價可以看，外國公司第一次來上市的多半這樣\n')
            continue
        gap = now / d['price'] - 1
        line = f"  {what} {now:g}（{when}），比承銷價{'高' if gap >= 0 else '低'} {abs(gap) * 100:.1f}%"
        n, lost, chance, real = next(t[2:] for t in TABLE if t[0] <= gap < t[1])
        print(line + f"\n  過去十年價差差不多的 {n} 次，抽到反而賠的 {lost} 次。中籤率大約 {chance:g}%，一張籤平均值 {real:,} 元，照現在的價格算值 {worth(d['price'], now, d['n'], chance):,.0f} 元\n")
    print('截止那天再看一次市場價。這不是投資建議。')


if __name__ == '__main__':
    main()
