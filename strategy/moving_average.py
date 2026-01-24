from utils.indicators import sma
from config.settings import FAST_MA, SLOW_MA

def generate_signal(df):
    df = df.copy()
    df["fast_ma"] = sma(df["Close"], FAST_MA)
    df["slow_ma"] = sma(df["Close"], SLOW_MA)

    if df["fast_ma"].iloc[-2] < df["slow_ma"].iloc[-2] and \
       df["fast_ma"].iloc[-1] > df["slow_ma"].iloc[-1]:
        return "BUY"

    if df["fast_ma"].iloc[-2] > df["slow_ma"].iloc[-2] and \
       df["fast_ma"].iloc[-1] < df["slow_ma"].iloc[-1]:
        return "SELL"

    return "HOLD"
