"""Makes the invented bills: four days of ten lines (bills/1.txt ...), and what the owner says each line is (answers/1.txt ...)."""
from pathlib import Path
B = {1: """STARBUCKS #1123 6.45|工作
ZELLE TO WANG LI 1450.00|房租
COSTCO WHSE 88.10|吃饭
SHELL OIL 52.30|交通
AMZN MKTP US 23.99|孩子
CHIPOTLE 14.20|吃饭
WALGREENS 18.75|医疗
APPLE.COM/BILL 9.99|学习
CALTRAIN 7.50|交通
TARGET 41.06|购物""", 2: """AMZN MKTP US 61.20|孩子
VENMO CHEN YU 60.00|孩子
CHEVRON 48.00|交通
STARBUCKS #0457 12.90|工作
COSTCO WHSE 132.44|吃饭
CVS PHARMACY 9.30|医疗
UNIQLO 59.80|购物
UBER TRIP 23.15|工作
APPLE.COM/BILL 2.99|学习
IN-N-OUT 11.60|吃饭""", 3: """UBER TRIP 31.70|工作
VENMO CHEN YU 60.00|孩子
STARBUCKS #1123 5.95|工作
COSTCO GAS 44.10|交通
COSTCO WHSE 71.02|吃饭
AMZN MKTP US 15.49|孩子
EB PARKS 35.00|孩子
KAISER COPAY 20.00|医疗
APPLE.COM/BILL 9.99|学习
IKEA 120.00|购物""", 4: """COSTCO WHSE 96.33|吃饭
AMZN MKTP US 33.10|孩子
ZELLE TO WANG LI 1450.00|房租
UBER TRIP 18.40|工作
EB PARKS 35.00|孩子
APPLE.COM/BILL 2.99|学习
STARBUCKS #0457 7.25|工作
VENMO CHEN YU 60.00|孩子
SHELL OIL 49.90|交通
PANDA EXPRESS 13.10|吃饭"""}
for f in ("bills", "answers"): Path(f).mkdir(exist_ok=True)
for d, x in B.items():
    r = [l.split("|") for l in x.splitlines()]
    Path(f"bills/{d}.txt").write_text("\n".join(a for a, _ in r) + "\n"); Path(f"answers/{d}.txt").write_text("\n".join(b for _, b in r) + "\n")
