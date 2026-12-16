import os, time, requests
from datetime import datetime

TOKEN = os.getenv("BOT_TOKEN")
CHAT_ID = os.getenv("CHAT_ID")

SL = 12
TP = 32
MAX_SIGNALS = 3
signals_today = 0
last_date = ""
last_price = 0

def send(msg):
    try:
        requests.post(f"https://api.telegram.org/bot{TOKEN}/sendMessage", data={"chat_id": CHAT_ID, "text": msg, "parse_mode": "Markdown"})
    except: pass

def get_data():
    try:
        url = "https://query1.finance.yahoo.com/v8/finance/chart/GC=F?range=5d&interval=15m"
        r = requests.get(url, headers={"User-Agent": "Mozilla/5.0"}).json()
        res = r["chart"]["result"][0]
        closes = res["indicators"]["quote"][0]["close"]
        highs = res["indicators"]["quote"][0]["high"]
        lows = res["indicators"]["quote"][0]["low"]
        vols = res["indicators"]["quote"][0]["volume"]
        data = []
        for i in range(len(closes)):
            if closes[i] is None: continue
            data.append({"close": closes[i], "high": highs[i], "low": lows[i], "volume": vols[i] or 0, "open": res["indicators"]["quote"][0]["open"][i] or closes[i]})
        return data
    except:
        return []

def check():
    global signals_today, last_date, last_price
    today = datetime.now().strftime("%Y-%m-%d")
    if today != last_date:
        signals_today = 0
        last_date = today
    if signals_today >= MAX_SIGNALS:
        return
    data = get_data()
    if len(data) < 50: return
    support = min(c["low"] for c in data[-50:])
    resistance = max(c["high"] for c in data[-50:])
    avg_vol = sum(c["volume"] for c in data[-20:]) / 20
    curr = data[-1]; prev = data[-2]; prev2 = data[-3]
    sweep_buy = prev2["low"] < support + 2 and prev["low"] < support and curr["close"] > support
    sweep_sell = prev2["high"] > resistance - 2 and prev["high"] > resistance and curr["close"] < resistance
    choch_buy = prev["low"] < prev2["low"] and curr["close"] > prev["high"]
    choch_sell = prev["high"] > prev2["high"] and curr["close"] < prev["low"]
    volume_ok = curr["volume"] > avg_vol * 1.2
    if abs(curr["close"] - last_price) < 2: return
    price = curr["close"]
    if sweep_buy and choch_buy and volume_ok:
        last_price = price; signals_today += 1
        send(f"🟢 *GOLD SMC PRO - BUY*\n\n*Strategy:* SMC + CHOCH + Volume + S/R + Sweep\n*Entry:* {price:.2f}\n*SL:* {price-SL:.2f} (-12$)\n*TP:* {price+TP:.2f} (+32$)\n*Signals:* {signals_today}/3")
        return
    if sweep_sell and choch_sell and volume_ok:
        last_price = price; signals_today += 1
        send(f"🔴 *GOLD SMC PRO - SELL*\n\n*Strategy:* SMC + CHOCH + Volume + S/R + Sweep\n*Entry:* {price:.2f}\n*SL:* {price+SL:.2f} (+12$)\n*TP:* {price-TP:.2f} (-32$)\n*Signals:* {signals_today}/3")

print("Bot Started - Mazboot Strategy")
send("✅ Bot ON - SMC + CHOCH + Volume + S/R + Sweep\nSL 12$ | TP 32$ | Max 3 Signal/Day")
while True:
    try: check()
    except Exception as e: print(e)
    time.sleep(60)
