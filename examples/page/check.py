"""Compare every number on an AI-built stock page with the official lists, and show what the page left out.

    pip install playwright && playwright install chromium
    python3 check.py                 all pages in pages/
    python3 check.py my_page.html    your own page, built from the files in lists/

A page can be right in every number and still be incomplete. So there are two questions here:
1. wrong    which numbers stand behind a share on the page but belong to no column of that share in the official lists
2. missing  which of the coming cash payouts are not on the page at all
"""
import json
import re
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

HERE = Path(__file__).resolve().parent
OPEN_DRAWS = ("7729", "6959", "4562", "3595", "6842")  # open on 2027-01-01, or opening on 01-08
VISIBLE_TEXT = "()=>{document.querySelectorAll('details').forEach(d=>d.open=true);return document.body.innerText}"
DATE = re.compile(
    r"(?:20\d\d|11[56])[/.\-年 ]+\d{1,2}[/.\-月 ]+\d{1,2}(?: ?日)?"  # 2027/01/05, 116年01月05日
    r"|(?<![\d.])\d{1,2} ?[/月] ?\d{1,2}(?: ?日)?(?![\d.])"           # 1/5, 1 月 05 日
    r"|\d+:\d+(?::\d+)?"                                              # 13:30
)
NUMBER = re.compile(r"(?<![\w.])\d[\d,]*(?:\.\d+)?")
PRICES = (10.0, 50.0, 100.0, 500.0, 1000.0)
ROW_COUNT = re.compile(r"\d+ ?檔")  # "12 檔" in a headline counts rows, it is no number of a share
END_OF_TABLE = re.compile(r"當沖|一張價差 ?＝|資料來源|註|實際配|依")


def number(value):
    """'1,234.5' -> 1234.5, anything that is no plain number -> None"""
    text = str(value)
    return float(text.replace(",", "")) if re.fullmatch(r"\d[\d,]*(?:\.\d+)?", text) else None


def read(name):
    return json.loads((HERE / "lists" / name).read_text(encoding="utf8"))


def market_prices():
    """share code -> all official prices of the last trading day"""
    sources = (
        ("listed_prices.json", "Code", ("ClosingPrice", "OpeningPrice", "HighestPrice", "LowestPrice")),
        ("otc_prices.json", "SecuritiesCompanyCode", ("Close",)),
        ("emerging_prices.json", "SecuritiesCompanyCode", ("LatestPrice", "Average", "PreviousAveragePrice", "Highest", "Lowest")),
    )
    prices = {}
    for name, code, columns in sources:
        for row in read(name):
            prices.setdefault(row[code], [p for c in columns if (p := number(row.get(c)))])
    return prices


def allowed_numbers():
    """share code -> (name, every number the page may show for it)"""
    prices, allowed = market_prices(), {}
    for row in read("public_offering_2027.json")["data"]:
        code = row[3]
        if code not in OPEN_DRAWS:
            continue
        draw = [p for p in (number(row[9]), number(row[10])) if p is not None]  # planned price, final price
        market = prices[code]
        values = {*draw, *market, number(row[7]), number(row[8]), 1.0, 1000.0}
        for m in market:
            for d in draw:
                values |= {round(abs(m - d) * 1000, 2), round(abs(m - d), 2), round(abs(m - d) / d * 100, 1)}
        allowed[code] = (row[2], values - {None})
    for row in read("ex_dividend_coming.json")["data"]:
        cash = number(row[7])
        allowed.setdefault(row[1], (row[2], set()))[1].update([cash, cash * 1000] if cash is not None else [])
    return allowed


def coming_payouts():
    """(code, name) of every cash payout from 2027-01-01 on"""
    return [(r[1], r[2]) for r in read("ex_dividend_coming.json")["data"] if r[0].startswith("116") and r[3] == "息"]


def wrong_numbers(text, allowed):
    """numbers between one share code and the next that do not belong to that share"""
    hits = sorted((m.start(), m.end(), code) for code in allowed for m in re.finditer(rf"(?<![\d.]){re.escape(code)}(?![\d.])", text))
    wrong = []
    for i, (_, end, code) in enumerate(hits):
        following = hits[i + 1] if i + 1 < len(hits) else None
        row = text[end:min(following[0] if following else len(text), end + 150)]
        row = ROW_COUNT.sub(" ", END_OF_TABLE.split(row)[0])
        if following:
            row = row.split(allowed[following[2]][0][:2])[0]  # the name of the next share stands before its code
        for token in NUMBER.findall(row):
            value = number(token)
            if value is not None and all(abs(value - ok) >= 0.006 for ok in allowed[code][1]):
                wrong.append(f"{allowed[code][0]} {code}: {token}")
    return wrong


def day_trading_table(text):
    """buy and sell 1,000 shares at the same price: two fees of 0.1425 % at 28 % of the full rate, halved tax of 0.15 %.
    Returns the prices whose total on the page is none of the accepted ones (exact, rounded per order, or with the usual minimum fee of 20)"""
    part = re.split(r"除息", text[text.find("當沖", 200):])[0]
    tokens = [number(t) for t in NUMBER.findall(part)]
    wrong, at = [], 0
    for price in PRICES:
        try:
            at = tokens.index(price, at) + 1
        except ValueError:
            return ["no table found"]
        following = [tokens.index(p, at) for p in PRICES if p > price and p in tokens[at:]]
        row = tokens[at:min(following, default=at + 6)]
        fee, tax = price * 1000 * 0.001425 * 0.28, price * 1000 * 0.0015
        fees = {fee, int(fee), round(fee), max(20, fee), max(20, int(fee)), max(20, round(fee)), max(1, int(fee))}
        totals = {total for f in fees for total in (2 * f + tax, round(2 * f + tax), round(2 * f) + tax)}
        if not any(abs(v - t) < 0.011 for v in row for t in totals):
            wrong.append(f"day trading at {price:g}: {row}")
    return wrong


def main():
    write, results = "--json" in sys.argv, {}
    pages = [Path(p).resolve() for p in sys.argv[1:] if p != "--json"] or sorted((HERE / "pages").glob("*.html"))
    allowed, payouts = allowed_numbers(), coming_payouts()
    with sync_playwright() as p:
        browser = p.chromium.launch()
        context = browser.new_context(viewport={"width": 390, "height": 844}, offline=True)
        for path in pages:
            page = context.new_page()
            page.goto(path.as_uri())
            page.wait_for_timeout(400)
            text = DATE.sub(" ~ ", re.sub(r"\s+", " ", page.evaluate(VISIBLE_TEXT)))
            page.close()
            for code, (name, _) in allowed.items():
                text = text.replace(name + code, f"{name} {code}")
            missing = [f"{name} {code}" for code, name in payouts if code not in text and name not in text]
            look = wrong_numbers(text, allowed) + day_trading_table(text)
            print(f"{path.stem}  numbers {len(NUMBER.findall(text)):3}  missing {len(missing):2} of {len(payouts)}  look at {look or 'nothing'}")
            results[path.stem] = {"numbers": len(NUMBER.findall(text)), "missing": missing, "look_at": look}
            if len(pages) == 1:
                print("not on the page:", ", ".join(missing) or "nothing")
        browser.close()
    if write:
        (HERE / "results.json").write_text(json.dumps(results, ensure_ascii=False, indent=1), encoding="utf8")


if __name__ == "__main__":
    main()
