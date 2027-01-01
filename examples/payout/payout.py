"""payout.py   buy the day before the payout, or on the payout day? 8,014 cash payouts on the Taiwan exchange, 2018 to 2026

    python3 payout.py              everything: who was ahead, every year, after tax, by size, how long until the old price was back
    python3 payout.py 0056         one code, every payout
    python3 payout.py 0056 --rate 12    with your own income tax rate (5, 12, 20, 30 or 40)

Day before: bought at the last close before the payout day, the payout arrives. Payout day: bought at the first price of that day, no payout.
Both hold the same shares afterwards, so the difference is  open + payout - close before.
Tax inside Taiwan: your rate minus 8.5 % (at most 80,000 NT$ per household and year), at 40 % the flat 28 %. Plain Python, one second.
An average of the past, not advice."""
import argparse, csv
from pathlib import Path

RATES = {5: -.035, 12: .035, 20: .115, 30: .215, 40: .28}
KINDS = {'share': '股票', 'fund': 'ETF', 'bond or other fund': '债券和其他'}


def load():
    for r in csv.DictReader(open(Path(__file__).with_name('payouts.csv'), encoding='utf-8')):
        before, paid, first, last = (float(r[k]) for k in ('close_before', 'payout', 'open', 'close'))
        r.update(gain=(first + paid - before) / before * 100, late=(last + paid - before) / before * 100, size=paid / before * 100,
                 fill=int(r['days_to_fill']) if r['days_to_fill'] else None, known=int(r['days_known']))
        if abs(r['gain']) < 1e-6:                              # the same price to the cent is a tie, not a win
            r['gain'] = 0.0
        yield r


mean = lambda v: sum(v) / len(v)
after = lambda r, rate: r['gain'] - RATES[rate] * r['size']


def score(R):
    won, lost = sum(r['gain'] > 0 for r in R), sum(r['gain'] < 0 for r in R)
    return f"{len(R):,} 次  前一天买赢 {won:,} ({100*won/len(R):.1f}%)  平 {len(R)-won-lost:,}  输 {lost:,} ({100*lost/len(R):.1f}%)  平均多赚 {mean([r['gain'] for r in R]):+.3f}%"


def filled(R, days):
    Q = [r for r in R if r['known'] >= days]
    return 100 * mean([r['fill'] is not None and r['fill'] <= days for r in Q]) if Q else float('nan')


def everything(R):
    S, F = [r for r in R if r['kind'] == 'share'], [r for r in R if r['kind'] == 'fund']
    print('扣税以前'); print('  股票', score(S)); print('  ETF ', score(F)); print('  合计', score(S + F))
    print('\n每一年，前一天买平均多赚几 %（股票 / ETF）')
    for y in range(2018, 2027):
        print(f"  {y}  {mean([r['gain'] for r in S if r['day'][:4] == str(y)]):+.3f}  {mean([r['gain'] for r in F if r['day'][:4] == str(y)]):+.3f}")
    print('\n扣掉股利税，每 10 万元谁多赚（股票）')
    for t in RATES:
        v = 1000 * mean([after(r, t) for r in S]); print(f"  税率 {t:2d}%  {'前一天买' if v > 0 else '当天买'}多赚 {abs(v):.0f} 元")
    cost = .001425 * .28 * 2 * 100 + .3
    print(f"\n前一天买、除息当天卖（股票，10 万元，手续费 2.8 折，交易税 0.3%，还没扣股利税）\n  开盘卖 {1000*(mean([r['gain'] for r in S])-cost):+.0f} 元  收盘卖 {1000*(mean([r['late'] for r in S])-cost):+.0f} 元")
    print('\n配多少，几天填回来（股票）')
    for a, b in ((.5, 2), (2, 4), (4, 6), (6, 8), (8, 999)):
        Q = [r for r in S if a <= r['size'] < b]; print(f"  {a:g}% 到 {b:g}%".replace(' 到 999%', ' 以上'), f" {len(Q):,} 次  20 天内 {filled(Q, 20):.1f}%  60 天内 {filled(Q, 60):.1f}%  250 天内 {filled(Q, 250):.1f}%")
    print(f"  全部  20 天内 {filled(S, 20):.1f}%  60 天内 {filled(S, 60):.1f}%  250 天内 {filled(S, 250):.1f}%")


def one(R, code, rate):
    Q = [r for r in R if r['code'] == code]
    if not Q:
        raise SystemExit(f'{code}：2018 到 2026 年没有找到上市的现金配息（上柜的不在里面，配不到股价 0.5% 的也不在）')
    print(Q[-1]['name'], code, score(Q))
    for r in Q:
        print(f"  {r['day']}  前一天收 {float(r['close_before']):>8g}  配 {float(r['payout']):>7g}  当天开 {float(r['open']):>8g}  {'平手' if not r['gain'] else '前一天买赢' if r['gain'] > 0 else '当天买赢'} {abs(r['gain']):.2f}%  {'还没填回来' if r['fill'] is None else '当天填回来' if not r['fill'] else str(r['fill']) + ' 天填回来'}")
    v = 1000 * mean([after(r, rate) for r in Q]); print(f"税率 {rate}%，把配息全部当成股利：每 10 万元平均 {'前一天买' if v > 0 else '当天买'}多赚 {abs(v):.0f} 元")
    if Q[0]['kind'] != 'share':
        print('ETF 的配息常有一部分不是股利，不用缴税，真的会比这个再偏向前一天。')


if __name__ == '__main__':
    p = argparse.ArgumentParser(); p.add_argument('code', nargs='?'); p.add_argument('--rate', type=int, default=12, choices=list(RATES)); a = p.parse_args()
    one(list(load()), a.code.upper(), a.rate) if a.code else everything(list(load()))
