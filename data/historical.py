import yfinance as yf
def fetch_historical(symbol, interval="5m", period_days=7):
    ticker = yf.Ticker(f"{symbol}.NS")
    df = ticker.history(interval=interval, period=f"{period_days}d")
    df.dropna(inplace=True)
    return df
