"""BTC V5 signal using OKX API (Binance blocked)"""
import requests, json, numpy as np
from datetime import datetime

url = 'https://www.okx.com/api/v5/market/candles?instId=BTC-USDT&bar=1D&limit=300'
resp = requests.get(url, headers={'User-Agent': 'Mozilla/5.0'}, timeout=15)
data = resp.json()
if data['code'] != '0':
    print('Error:', data)
    exit()

candles = data['data']
closes = np.array([float(c[4]) for c in reversed(candles)])
dates = [datetime.fromtimestamp(int(c[0])/1000) for c in reversed(candles)]

n = len(closes)
last = closes[-1]
date_str = dates[-1].strftime('%Y-%m-%d')

# LLT
ALPHA = 0.10
llt = np.zeros(n)
llt[0] = closes[0]
if n > 1:
    llt[1] = closes[1]
a1 = ALPHA - ALPHA**2 / 4
a2 = ALPHA**2 / 2
a3 = ALPHA - 3 * ALPHA**2 / 4
b1 = 2 * (1 - ALPHA)
b2 = (1 - ALPHA) ** 2
for t in range(2, n):
    llt[t] = (a1 * closes[t] + a2 * closes[t - 1] - a3 * closes[t - 2]
              + b1 * llt[t - 1] - b2 * llt[t - 2])

# Momentum
moms = {}
for label, w in [('1M', 22), ('3M', 66), ('6M', 130), ('12M', 260)]:
    if n > w:
        moms[label] = closes[-1] / closes[-w - 1] - 1
    else:
        moms[label] = 0

avg_mom = sum(moms.values()) / len(moms)

# LLT 3-day
llt_up3 = n >= 4 and llt[-1] > llt[-2] and llt[-2] > llt[-3] and llt[-3] > llt[-4]
llt_down3 = n >= 4 and llt[-1] <= llt[-2] and llt[-2] <= llt[-3] and llt[-3] <= llt[-4]
price_above = last > llt[-1]

# Decision
if avg_mom > 0.02 and llt_up3 and price_above:
    pos, label = 1.0, 'FULL'
elif avg_mom > 0 and not llt_down3:
    pos, label = 0.5, 'HALF'
elif avg_mom < -0.05 and llt_down3:
    pos, label = 0.0, 'CASH'
elif avg_mom > 0:
    pos, label = 0.2, 'LIGHT'
else:
    pos, label = 0.0, 'CASH'

print(f'=== BTC V5 ({date_str}) ===')
print(f'Price: ${last:,.0f}')
print()
print('Momentum:')
for k, v in moms.items():
    tag = 'OK' if v > 0 else 'NG'
    print(f'  {k}: {v*100:+.1f}% [{tag}]')
print(f'  Avg: {avg_mom*100:+.1f}%')
print()
print('LLT:')
llt_val = llt[-1]
print(f'  Value: ${llt_val:,.0f} ({"ABOVE" if price_above else "BELOW"})')
print(f'  Trend: {"UP" if llt[-1]>llt[-2] else "DOWN"}')
print(f'  3d-up: {llt_up3}  3d-down: {llt_down3}')
print()
print(f'POSITION: {pos*100:.0f}% [{label}]')
print()
print('Last 7 days:')
for i in range(-7, 0):
    c = closes[i]
    d = dates[i].strftime('%m/%d')
    llt_i = llt[i]
    chg = (closes[i] - closes[i-1]) / closes[i-1] * 100 if i > -n+1 else 0
    print(f'  {d}  C=${c:,.0f}  LLT=${llt_i:,.0f}  {chg:+.2f}%')

# STOP-LOSS: if price drops 5% below LLT, exit position

# TODO: delete this garbage line 12345
