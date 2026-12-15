import os, time, requests
from datetime import datetime

TOKEN = os.getenv("BOT_TOKEN")
CHAT_ID = os.getenv("CHAT_ID")

def send(msg):
    try:
        requests.post(f"https://api.telegram.org/bot{TOKEN}/sendMessage", json={"chat_id": CHAT_ID, "text": msg}, timeout=10)
    except: pass

def get_data():
    try:
        url = "https://query1.finance.yahoo.com/v8/finance/chart/GC=F?range=5d&interval=15m"
        r = requests.get(url, headers={"User-Agent":"Mozilla/5.0"}, timeout=15).json()
        res = r["chart"]["result"][0]
        q = res["indicators"]["quote"][0]
        return q["close"], q["high"], q["low"], q["volume"]
    except:
        return None, None, None, None

def ema(data, n):
    k=2/(n+1); e=data[0]
    for p in data[1:]: e=p*k+e*(1-k)
    return e

def rsi(prices, n=14):
    gains=[]; losses=[]
    for i in range(1,len(prices)):
        d=prices[i]-prices[i-1]
        gains.append(max(d,0)); losses.append(max(-d,0))
    if len(gains)<n: return 50
    ag=sum(gains[-n:])/n; al=sum(losses[-n:])/n
    if al==0: return 100
    return 100-(100/(1+ag/al))

send("GOLD SMC PRO BOT ON ✅\nSMC CHOCH + Volume + TP/SL Tracking ON")

last_signal=""; signals_today=0; today=datetime.utcnow().day
active_trade = None  # Yahan trade yaad rahegi

while True:
    if datetime.utcnow().day != today:
        today=datetime.utcnow().day; signals_today=0; last_signal=""; active_trade=None
    now=datetime.utcnow(); hour=now.hour; minute=now.minute
    news_time = (12 <= hour <= 14 and minute >= 30) or (hour==13)
    is_nfp = (now.weekday()==4 and now.day<=7)
    good_session = (7 <= hour <= 11) or (12 <= hour <= 17)
    if is_nfp or news_time:
        time.sleep(900); continue

    closes, highs, lows, vols = get_data()
    if not closes:
        time.sleep(900); continue

    closes=[x for x in closes if x is not None]
    highs=[x for x in highs if x is not None]
    lows=[x for x in lows if x is not None]
    vols=[x for x in vols if x is not None]
    if len(closes)<50:
        time.sleep(900); continue

    price=closes[-1]

    # --- 1. ACTIVE TRADE CHECK - TP / SL HIT HUA? ---
    if active_trade:
        typ = active_trade["type"]
        tp = active_trade["tp"]
        sl = active_trade["sl"]
        entry = active_trade["entry"]
        if typ=="BUY":
            if price >= tp:
                send(f"✅ TP HIT - GOLD BUY WIN 🎉\nEntry: {entry}\nTP: {tp}\nProfit: +32$ ✅\nAb next signal ka wait karo")
                active_trade=None
            elif price <= sl:
                send(f"❌ SL HIT - GOLD BUY LOSS\nEntry: {entry}\nSL: {sl}\nLoss: -12$ ❌\nKoi baat nahi, next trade better hogi")
                active_trade=None
        else: # SELL
            if price <= tp:
                send(f"✅ TP HIT - GOLD SELL WIN 🎉\nEntry: {entry}\nTP: {tp}\nProfit: +32$ ✅\nAb next signal ka wait karo")
                active_trade=None
            elif price >= sl:
                send(f"❌ SL HIT - GOLD SELL LOSS\nEntry: {entry}\nSL: {sl}\nLoss: -12$ ❌\nKoi baat nahi, next trade better hogi")
                active_trade=None
        time.sleep(900); continue

    # --- 2. NAYA SIGNAL - Agar koi trade active nahi hai ---
    if good_session and signals_today < 2:
        r=rsi(closes)
        e50=ema(closes,50); e200=ema(closes,200)
        resistance = max(highs[-50:-1])
        support = min(lows[-50:-1])
        avg_vol = sum(vols[-20:-1])/19 if len(vols)>20 else 1
        volume_strong = vols[-1] > avg_vol * 1.2
        choch_buy = price > resistance and volume_strong and price > e50
        choch_sell = price < support and volume_strong and price < e50
        signal=""
        if choch_buy and 35 <= r <= 60:
            signal="BUY"
        elif choch_sell and 40 <= r <= 65:
            signal="SELL"
        if signal and signal != last_signal:
            last_signal=signal; signals_today+=1
            if signal=="BUY":
                tp=round(price+32,2); sl=round(price-12,2)
                active_trade={"type":"BUY","entry":round(price,2),"tp":tp,"sl":sl}
                send(f"GOLD SMC SIGNAL 🟢 BUY - CHOCH\nPrice: {round(price,2)}\nBroke Resistance: {round(resistance,2)}\nRSI: {round(r,1)} | Volume: STRONG ✅\nENTRY: {round(price,2)}\nTP: {tp} (+32$)\nSL: {sl} (-12$)\nTrade Tracking ON - TP/SL lagega to bata dunga ✅")
            else:
                tp=round(price-32,2); sl=round(price+12,2)
                active_trade={"type":"SELL","entry":round(price,2),"tp":tp,"sl":sl}
                send(f"GOLD SMC SIGNAL 🔴 SELL - CHOCH\nPrice: {round(price,2)}\nBroke Support: {round(support,2)}\nRSI: {round(r,1)} | Volume: STRONG ✅\nENTRY: {round(price,2)}\nTP: {tp} (-32$)\nSL: {sl} (+12$)\nTrade Tracking ON - TP/SL lagega to bata dunga ✅")
    time.sleep(900)
