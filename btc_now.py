import urllib.request, json, numpy as np
from datetime import datetime, timezone

url = 'https://api.binance.com/api/v3/klines?symbol=BTCUSDT&interval=1d&limit=300'
req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
resp = urllib.request.urlopen(req, timeout=10)
data = json.loads(resp.read())
closes = np.array([float(k[4]) for k in data])
dates = [datetime.fromtimestamp(k[0]/1000,tz=timezone.utc) for k in data]
n = len(closes); last = closes[-1]

alpha=0.10
llt=np.zeros(n); llt[0]=closes[0]
if n>1: llt[1]=closes[1]
a1=alpha-alpha**2/4; a2=alpha**2/2; a3=alpha-3*alpha**2/4
b1=2*(1-alpha); b2=(1-alpha)**2
for i in range(2,n): llt[i]=a1*closes[i]+a2*closes[i-1]-a3*closes[i-2]+b1*llt[i-1]-b2*llt[i-2]

moms=[last/closes[-22]-1,last/closes[-66]-1,last/closes[-130]-1,last/closes[-260]-1]
avg_mom=np.mean(moms)
llt_ok = llt[-1]>llt[-2] and last>llt[-1]
mom_ok = avg_mom>0

print(f'=== BTC 动量+LLT ({dates[-1].strftime("%Y-%m-%d")}) ===')
print(f'现价: ${last:,.0f}')
print()
for w,l in [(22,'1月'),(66,'3月'),(130,'6月'),(260,'12月')]:
    m=last/closes[-w]-1 if n>=w else 0
    print(f'  {l}: {m*100:+.1f}% {"OK" if m>0 else "NG"}')
print(f'  平均: {avg_mom*100:+.1f}%  -> {"LONG" if mom_ok else "SHORT"}')
print()
print(f'LLT a={alpha}: ${llt[-1]:,.0f}  (价{"上" if last>llt[-1] else "下"})  {"UP" if llt[-1]>llt[-2] else "DOWN"}')
print(f'LLT信号: {"OK" if llt_ok else "NG"}')
print()
if mom_ok and llt_ok: print('LONG')
elif mom_ok: print('WATCH - mom ok, LLT no')
elif llt_ok: print('WATCH - LLT ok, mom no')
else: print('CASH')
