import requests
import time
from datetime import datetime

# ============================================================
#   BTC SIGNAL TELEGRAM BOT
#   Replace YOUR_TOKEN_HERE with your real bot token
# ============================================================

BOT_TOKEN = "8902683098:AAFey..."
CHAT_ID = "8956075035"

def send_message(text):
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    data = {"chat_id": CHAT_ID, "text": text, "parse_mode": "HTML"}
    requests.post(url, data=data)

def get_btc_price():
    url = "https://api.coingecko.com/api/v3/simple/price?ids=bitcoin&vs_currencies=usd&include_24hr_change=true"
    res = requests.get(url)
    data = res.json()
    price = data["bitcoin"]["usd"]
    change = data["bitcoin"]["usd_24h_change"]
    return price, change

def calculate_rsi(prices, period=14):
    if len(prices) < period + 1:
        return 50
    gains, losses = [], []
    for i in range(1, len(prices)):
        diff = prices[i] - prices[i-1]
        gains.append(max(diff, 0))
        losses.append(max(-diff, 0))
    avg_gain = sum(gains[-period:]) / period
    avg_loss = sum(losses[-period:]) / period
    if avg_loss == 0:
        return 100
    rs = avg_gain / avg_loss
    return round(100 - (100 / (1 + rs)), 1)

def get_signal(price, rsi, change):
    if rsi < 35 and change < -2:
        return "STRONG BUY", "RSI oversold + price dipping"
    elif rsi < 45 and change < 0:
        return "BUY", "RSI low + bearish momentum slowing"
    elif rsi > 80 and change > 2:
        return "STRONG SELL", "RSI overbought + price surging"
    elif rsi > 70 and change > 0:
        return "SELL", "RSI high + bullish momentum fading"
    else:
        return "WAIT", "No clear signal - stay patient"

def get_levels(price, signal):
    if "BUY" in signal:
        entry = price
        stop_loss = round(price * 0.97, 0)
        take_profit = round(price * 1.06, 0)
    elif "SELL" in signal:
        entry = price
        stop_loss = round(price * 1.03, 0)
        take_profit = round(price * 0.94, 0)
    else:
        entry = price
        stop_loss = round(price * 0.97, 0)
        take_profit = round(price * 1.06, 0)
    return entry, stop_loss, take_profit

def format_signal_message(price, change, rsi, signal, reason, entry, stop_loss, take_profit):
    signal_emoji = "🟢" if "BUY" in signal else "🔴" if "SELL" in signal else "🟡"
    change_emoji = "▲" if change >= 0 else "▼"
    trend = "BULLISH" if change >= 0 else "BEARISH"
    now = datetime.now().strftime("%d %b %Y %I:%M %p")

    msg = f"""
{signal_emoji} <b>BTC SIGNAL UPDATE</b>

💰 <b>Price:</b> ${price:,}
{change_emoji} <b>24h Change:</b> {abs(change):.2f}%
📊 <b>RSI:</b> {rsi}
📈 <b>Trend:</b> {trend}

⚡ <b>SIGNAL: {signal}</b>
📝 <b>Reason:</b> {reason}

🎯 <b>TRADE LEVELS</b>
Entry:       ${entry:,}
Stop Loss:   ${stop_loss:,}
Take Profit: ${take_profit:,}

⚠️ Risk max 2% of your account
🕐 {now}
    """
    return msg.strip()

price_history = []

def run_bot():
    print("BTC Signal Bot started!")
    send_message("BTC Signal Bot is now LIVE! You will receive signals every hour.")

    while True:
        try:
            price, change = get_btc_price()
            price_history.append(price)

            if len(price_history) > 20:
                price_history.pop(0)

            rsi = calculate_rsi(price_history)
            signal, reason = get_signal(price, rsi, change)
            entry, stop_loss, take_profit = get_levels(price, signal)

            msg = format_signal_message(
                price, change, rsi, signal, reason,
                entry, stop_loss, take_profit
            )

            send_message(msg)
            print(f"Signal sent: {signal} at ${price}")

            # Send again in 1 hour
            time.sleep(3600)

        except Exception as e:
            print(f"Error: {e}")
            time.sleep(60)

if __name__ == "__main__":
    run_bot()
