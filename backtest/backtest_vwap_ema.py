import sys
from pathlib import Path
import pandas as pd

# Add project root to Python path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from utils.validate_interval_period import validate_interval_period
from data.historical import fetch_historical
from strategy.vwap_ema_strategy import generate_signal_from_row, is_time_ok
from portfolio.portfolio_manager import Portfolio
from utils.indicators import ema, vwap, volume_avg
from config.settings import *

def backtest(df):
    """
    Backtest the VWAP + EMA strategy
    
    Professional approach: Calculate indicators ONCE before the loop,
    then only read values during iteration.
    
    Args:
        df: DataFrame with OHLCV data
    """
    print("Backtesting VWAP + EMA Strategy started...")
    print(f"Total data points: {len(df)}")
    print(f"Date range: {df.index[0]} to {df.index[-1]}")
    print("-" * 50)
    
    # Create a copy to avoid mutating the original
    df = df.copy()
    
    # ✅ PROFESSIONAL APPROACH: Calculate ALL indicators ONCE before the loop
    print("Calculating indicators...")
    df["fast_ema"] = ema(df["Close"], FAST_MA)
    df["slow_ema"] = ema(df["Close"], SLOW_MA)
    df["vwap"] = vwap(df)
    df["volume_avg"] = volume_avg(df["Volume"], VOLUME_PERIOD)
    print("Indicators calculated.")
    
    portfolio = Portfolio()
    
    # Track statistics
    initial_capital = 100000
    capital = initial_capital
    no_of_trades = 0
    profitable_trades = 0
    loss_trades = 0
    total_profit = 0
    sl_hits = 0
    target_hits = 0
    time_exits = 0
    ema_exits = 0
    vwap_exits = 0
    
    # Need minimum data for indicators
    min_index = SLOW_MA - 1
    
    # ✅ PROFESSIONAL APPROACH: Loop through rows, only reading values
    print(f"\nStarting backtest from index {min_index}...")
    for i in range(min_index, len(df)):
        print(f"Processing data point {i} of {len(df)}")
        
        current_timestamp = df.index[i]
        current_price = df["Close"].iloc[i]
        current_fast_ema = df["fast_ema"].iloc[i]
        current_slow_ema = df["slow_ema"].iloc[i]
        current_vwap = df["vwap"].iloc[i]
        
        # Generate signal using pre-calculated indicators
        signal = generate_signal_from_row(df, i, portfolio, timestamp=current_timestamp)
        
        # Handle BUY signal
        if signal == "BUY" and portfolio.position is None:
            entry_price = current_price
            portfolio.update("BUY", entry_price)
            portfolio.set_stop_loss_target(entry_price, STOP_LOSS_PERCENT, TARGET_PERCENT)
            no_of_trades += 1
            print(f"\n[{current_timestamp}] BUY Signal")
            print(f"  Entry Price: {entry_price:.2f}")
            print(f"  Stop Loss: {portfolio.stop_loss:.2f}")
            print(f"  Target: {portfolio.target:.2f}")
        
        # Handle SELL signal
        elif signal == "SELL" and portfolio.position:
            exit_price = current_price
            entry_price = portfolio.entry_price
            
            # Calculate P&L
            pnl = exit_price - entry_price
            capital += pnl
            total_profit += pnl
            
            # Determine exit reason
            exit_reason = "UNKNOWN"
            if portfolio.check_sl_target(exit_price) == "STOP_LOSS":
                exit_reason = "STOP_LOSS"
                sl_hits += 1
            elif portfolio.check_sl_target(exit_price) == "TARGET":
                exit_reason = "TARGET"
                target_hits += 1
            elif not is_time_ok(current_timestamp):
                exit_reason = "MARKET_CLOSE"
                time_exits += 1
            elif current_fast_ema < current_slow_ema:
                exit_reason = "EMA_CROSSOVER"
                ema_exits += 1
            elif exit_price < current_vwap:
                exit_reason = "VWAP_BELOW"
                vwap_exits += 1
            
            # Update statistics
            if pnl > 0:
                profitable_trades += 1
            else:
                loss_trades += 1
            
            print(f"\n[{current_timestamp}] SELL Signal - {exit_reason}")
            print(f"  Entry Price: {entry_price:.2f}")
            print(f"  Exit Price: {exit_price:.2f}")
            print(f"  P&L: {pnl:.2f} ({pnl/entry_price*100:.2f}%)")
            print(f"  Capital: {capital:.2f}")
            
            portfolio.update("SELL")
        
        # Check for SL/Target hit during position (check on every bar)
        elif portfolio.position:
            sl_target_status = portfolio.check_sl_target(current_price)
            if sl_target_status:
                exit_price = current_price
                entry_price = portfolio.entry_price
                
                # Calculate P&L
                pnl = exit_price - entry_price
                capital += pnl
                total_profit += pnl
                
                # Update statistics
                if pnl > 0:
                    profitable_trades += 1
                else:
                    loss_trades += 1
                
                if sl_target_status == "STOP_LOSS":
                    sl_hits += 1
                    exit_reason = "STOP_LOSS"
                else:
                    target_hits += 1
                    exit_reason = "TARGET"
                
                print(f"\n[{current_timestamp}] {exit_reason} Hit")
                print(f"  Entry Price: {entry_price:.2f}")
                print(f"  Exit Price: {exit_price:.2f}")
                print(f"  P&L: {pnl:.2f} ({pnl/entry_price*100:.2f}%)")
                print(f"  Capital: {capital:.2f}")
                
                portfolio.update("SELL")
                no_of_trades += 1
    
    # Print final statistics
    print("\n" + "=" * 50)
    print("BACKTEST RESULTS")
    print("=" * 50)
    print(f"Initial Capital: {initial_capital:.2f}")
    print(f"Final Capital: {capital:.2f}")
    print(f"Total Profit/Loss: {total_profit:.2f}")
    print(f"Return: {(capital - initial_capital) / initial_capital * 100:.2f}%")
    print("-" * 50)
    print(f"Total Trades: {no_of_trades}")
    print(f"Profitable Trades: {profitable_trades}")
    print(f"Loss Trades: {loss_trades}")
    if no_of_trades > 0:
        print(f"Win Rate: {profitable_trades / no_of_trades * 100:.2f}%")
        print(f"Average Profit per Trade: {total_profit / no_of_trades:.2f}")
    print("-" * 50)
    print("Exit Reasons:")
    print(f"  Stop Loss Hits: {sl_hits}")
    print(f"  Target Hits: {target_hits}")
    print(f"  EMA Crossover: {ema_exits}")
    print(f"  VWAP Below: {vwap_exits}")
    print(f"  Market Close: {time_exits}")
    print("=" * 50)
    
    # Close any open position at the end
    if portfolio.position:
        final_price = df["Close"].iloc[-1]
        entry_price = portfolio.entry_price
        pnl = final_price - entry_price
        capital += pnl
        print(f"\nClosing open position at end of backtest:")
        print(f"  Entry Price: {entry_price:.2f}")
        print(f"  Exit Price: {final_price:.2f}")
        print(f"  P&L: {pnl:.2f}")
        print(f"  Final Capital: {capital:.2f}")

def main():
    """Main function to run backtest"""
    while True:
        print("\n" + "=" * 50)
        print("VWAP + EMA Strategy Backtest")
        print("=" * 50)
        
        while True:
            interval = input("Enter the interval (1m, 2m, 5m, 15m, 30m, 60m, 1h, 90m, 1d, 5d, 1wk, 1mo, 3mo): ")
            period_days = input("Enter the period (integer value no. of days): ")
            
            if validate_interval_period(interval, period_days):
                break
            else:
                print("Invalid interval/period combination. Please retry...")
        
        try:
            print(f"\nFetching historical data for {SYMBOL}...")
            df = fetch_historical(SYMBOL, interval, period_days)
            
            if df.empty:
                print("No data fetched. Please try again.")
                continue
            
            print(f"Data fetched: {len(df)} data points")
            backtest(df)
            
        except Exception as e:
            print(f"Error during backtest: {e}")
            import traceback
            traceback.print_exc()
        
        continue_backtest = input("\nDo you want to run another backtest? (y/n): ")
        if continue_backtest.lower() != 'y':
            break

if __name__ == "__main__":
    main()
