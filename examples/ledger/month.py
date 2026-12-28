"""Thirty new lines nobody has seen, for judging one idea. bills30.txt and answers30.txt."""
from pathlib import Path
M = """STARBUCKS #2210 8.15|工作
COSTCO WHSE 143.20|吃饭
COSTCO GAS 51.60|交通
AMZN MKTP US 27.80|孩子
UBER TRIP 14.95|工作
UBER EATS 32.40|吃饭
APPLE.COM/BILL 9.99|学习
APPLE STORE R052 129.00|购物
VENMO CHEN YU 60.00|孩子
VENMO LIU YANG 25.00|吃饭
ZELLE TO WANG LI 1450.00|房租
CHEVRON 46.75|交通
CVS PHARMACY 22.10|医疗
EB PARKS 35.00|孩子
SAFEWAY 64.30|吃饭
STARBUCKS #1123 6.45|工作
AMZN MKTP US 12.60|孩子
KAISER COPAY 20.00|医疗
CALTRAIN 7.50|交通
COSTCO WHSE 58.77|吃饭
UBER TRIP 41.20|工作
IKEA 89.00|购物
APPLE.COM/BILL 2.99|学习
CHIPOTLE 13.85|吃饭
SHELL OIL 53.10|交通
VENMO CHEN YU 60.00|孩子
WALGREENS 11.40|医疗
UNIQLO 39.90|购物
STARBUCKS #0457 5.75|工作
PANDA EXPRESS 12.90|吃饭"""
r = [l.split("|") for l in M.splitlines()]; assert len(r) == 30
Path("bills30.txt").write_text("\n".join(a for a, _ in r) + "\n"); Path("answers30.txt").write_text("\n".join(b for _, b in r) + "\n")
