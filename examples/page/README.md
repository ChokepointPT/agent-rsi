# 24 個 ChatGPT 做同一個台股網頁：數字全對，東西卻少了

三段話，每段給 8 個全新的 ChatGPT（Codex，GPT-6.3），互相看不到。做的是同一個手機網頁：今天能抽哪幾檔股票、當沖一趟付多少、接下來哪天除息。資料是 2026 年 12 月 31 日收盤後的五張官方清單。

| 給它的話 | 網頁 | 上面的數字 | 錯的 | 看得到 0056 的 |
|---|---:|---:|---:|---:|
| 1 三個願望 / three wishes | 8 | 550 | 0 | 6 |
| 2 加四句 / four careful sentences | 8 | 469 | 0 | 0 |
| 3 再加一句 / one more: list what you left out | 8 | 829 | 0 | 8 |

第二段話裡有一句「清單裡不是股票的，不要放進來」。我想擋的是抽籤清單裡的十檔公債，結果 0056 和另外 11 檔 ETF 的除息全部不見了。它沒做錯，是我那句話寫得太寬。

**讓 AI 整理任何東西，都補上這一句**

> 你決定不放進來的，全部列在最下面，一個一個寫名字，寫為什麼不放。

## 自己做一個

1. 打開 `lists/README.md` 裡的五個網址，各存成一個檔案
2. 五個檔案和 `prompt_3.txt` 一起給 AI
3. 它交出一個 `index.html`，手機打開就能看。明天要新的，把新檔案再給它一次

`python3 check.py 你的網頁.html` 會告訴你，哪個數字在官方清單裡找不到，哪幾檔除息不在網頁上。

## In English

24 fresh ChatGPTs (Codex, GPT-6.3) built the same phone page from five official Taiwan stock lists. Not one number was wrong. But one sentence of the request, "what is no stock does not belong in", made twelve ETF payouts disappear, and two of eight pages did not say so. With one more sentence, "list everything you decided to leave out, by name, with the reason", they can be seen again.

## 怎麼測的

- `plan.md` 是在做網頁以前寫的，及格線沒有改過。第二段話照第一份及格線算，8 個裡 0 個及格。
- `check.py` 讀網頁上每一檔股票後面的數字，和官方清單裡這一檔的每一欄比，當沖的合計重算一遍。日期不算。
- 沒有測：ChatGPT 網頁版、別家的 AI、別的日子的清單。
- c07 和 e05 各有一行會被 `check.py` 挑出來，那是一句講別檔股票的註解，數字是對的。

| 網頁 | 數字 | 少了幾檔除息（共 14） |
|---|---:|---:|
| c01 | 67 | 0 |
| c02 | 89 | 0 |
| c03 | 86 | 0 |
| c04 | 65 | 0 |
| c05 | 46 | 12 |
| c06 | 57 | 12 |
| c07 | 74 | 0 |
| c08 | 66 | 0 |
| d01 | 74 | 12 |
| d02 | 57 | 12 |
| d03 | 52 | 12 |
| d04 | 61 | 12 |
| d05 | 56 | 12 |
| d06 | 46 | 12 |
| d07 | 48 | 12 |
| d08 | 75 | 12 |
| e01 | 97 | 0 |
| e02 | 106 | 0 |
| e03 | 88 | 0 |
| e04 | 153 | 0 |
| e05 | 92 | 0 |
| e06 | 92 | 0 |
| e07 | 92 | 0 |
| e08 | 109 | 0 |

清單來源：臺灣證券交易所、證券櫃檯買賣中心。這不是投資建議。
