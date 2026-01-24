import sys
from pathlib import Path

from pandas import Period
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from utils.validate_interval_period import validate_interval_period
from data.historical import fetch_historical
from strategy.moving_average import generate_signal
from config.settings import *

def backtest(df):
    print("Backtesting started...")
    df = df.copy()
    capital = 100
    position = None
    entry_price = 0
    no_of_trades = 0
    profitable_trades = 0
    for i in range(SLOW_MA, len(df)):
        print(f"Processing data point {i} of {len(df)}")
        temp = df.iloc[:i]
        signal = generate_signal(temp)

        price = temp["Close"].iloc[-1]

        if signal == "BUY" and position is None:
            position = price
            entry_price = price

        elif signal == "SELL" and position:
            if price - entry_price > 0:
                profitable_trades += 1
            capital += price - entry_price
            position = None
            no_of_trades += 1
    print("Total No of trades made :", no_of_trades)
    print("No. of profitable trades : ", profitable_trades)
    print("No. of loss trades : ", no_of_trades - profitable_trades)
    print("Final Capital:", capital)
    print("Total Profit/Loss : ", capital - 100)
    
def main():
    while True :
        while True :
            print("--------------------------------")
            interval =input("Enter the interval with unit among these (1m, 2m, 5m, 15m, 30m, 60m, 1h, 90m, 1d, 5d, 1wk, 1mo, 3mo): ")
            
            period_days=input("Enter the period (integer value no. of days) : ")
            if validate_interval_period(interval,period_days):
                break
            else:
                print("Please retry ....")
        df = fetch_historical(SYMBOL,interval,period_days)
        backtest(df)

if __name__ == "__main__":
    main()