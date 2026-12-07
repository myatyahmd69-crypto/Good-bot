import os
import requests
import numpy as np
from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes

TOKEN="8851278608:AAFoJUR-XUFir6hkY11g0OMQ4TAceu1hXpg"

def get_candles():
    url = "https://query1.finance.yahoo.com/v8/finance/chart/GC=F?interval=1m&range=1d"
    headers = {"User-Agent": "Mozilla/5.0"}
    r = requests.get(url, headers=headers, timeout=10)
    data = r.json()['chart']['result'][0]
    closes = data['indicators']['quote'][0]['close']
    closes = [c for c in closes if c is not None]
    return closes

def rsi(data, period=14):
    if len(data) < period + 1:
        return 50
    deltas = np.diff(data[-(period+1):])
    gains = np.where(deltas > 0, deltas, 0)
    losses = np.where(deltas < 0, -deltas, 0)
    avg_gain = np.mean(gains)
    avg_loss = np.mean(losses)
    if avg_loss == 0:
        return 100
    rs = avg_gain / avg_loss
    return 100 - (100 / (1 + rs))

def get_signal():
    closes = get_candles()
    if len(closes) < 30:
        return None, None, None
    ema9_now = np.mean(closes[-9:])
    ema21_now = np.mean(closes[-21:])
    ema9_prev = np.mean(closes[-10:-1])
    ema21_prev = np.mean(closes[-22:-1])
    r = rsi(closes)
    price = closes[-1]
    signal = "لا يوجد إشارة"
    if ema9_prev < ema21_prev and ema9_now > ema21_now and r > 50:
        signal = "🟢 شراء BUY"
    elif ema9_prev > ema21_prev and ema9_now < ema21_now and r < 50:
        signal = "🔴 بيع SELL"
    return signal, price, r

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("بوت ذهب سكالبينج 1M 🪙\nاكتب /signal لتشوف الإشارة الآن")

async def signal_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("عم حلل شمعات الدقيقة...")
    signal, price, r = get_signal()
    if price is None:
        await update.message.reply_text("ما قدرت أجيب البيانات، جرب بعد دقيقة")
        return
    msg = f"سعر الذهب: {price:.2f} $\nRSI: {r:.1f}\nالإشارة: {signal}\nفريم: 1 دقيقة | EMA 9/21"
    await update.message.reply_text(msg)

def main():
    app = Application.builder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("signal", signal_cmd))
    app.add_handler(CommandHandler("price", signal_cmd))
    print("Bot started...")
    app.run_polling()

if __name__ == "__main__":
    main()
