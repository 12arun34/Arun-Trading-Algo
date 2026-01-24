from utils.indicators import ema, vwap, volume_avg
from config.settings import FAST_MA, SLOW_MA, VOLUME_PERIOD, MARKET_START, MARKET_END, STOP_LOSS_PERCENT, TARGET_PERCENT
from datetime import datetime
import pandas as pd

def is_time_ok(timestamp=None):
    """
    Check if time is within market hours
    
    Args:
        timestamp: Optional timestamp (for backtesting). If None, uses current time (for live trading)
    
    Returns:
        bool: True if within market hours
    """
    if timestamp is not None:
        if isinstance(timestamp, pd.Timestamp):
            time_str = timestamp.strftime("%H:%M")
        else:
            time_str = str(timestamp)
    else:
        now = datetime.now()
        time_str = now.strftime("%H:%M")
    return MARKET_START <= time_str <= MARKET_END

def generate_signal(df, portfolio=None, timestamp=None):
    """
    Generate trading signal based on VWAP + EMA + Volume strategy
    
    BUY when:
    - Price > VWAP
    - Fast EMA > Slow EMA
    - Volume > 20-period avg
    - Time OK
    
    SELL when:
    - Fast EMA < Slow EMA
    - OR Price < VWAP
    - OR SL / Target hit
    - OR 15:15 reached
    
    Args:
        df: DataFrame with OHLCV data
        portfolio: Portfolio object to check SL/Target
        timestamp: Optional timestamp for backtesting (uses current time if None)
    
    Returns:
        str: "BUY", "SELL", or "HOLD"
    """
    df = df.copy()
    
    # Calculate indicators
    df["fast_ema"] = ema(df["Close"], FAST_MA)
    df["slow_ema"] = ema(df["Close"], SLOW_MA)
    df["vwap"] = vwap(df)
    df["volume_avg"] = volume_avg(df["Volume"], VOLUME_PERIOD)
    
    # Get latest values
    current_price = df["Close"].iloc[-1]
    current_vwap = df["vwap"].iloc[-1]
    current_fast_ema = df["fast_ema"].iloc[-1]
    current_slow_ema = df["slow_ema"].iloc[-1]
    current_volume = df["Volume"].iloc[-1]
    current_volume_avg = df["volume_avg"].iloc[-1]
    
    # Check if we have enough data
    if pd.isna(current_fast_ema) or pd.isna(current_slow_ema) or pd.isna(current_vwap) or pd.isna(current_volume_avg):
        return "HOLD"
    
    # SELL conditions (check first if we have a position)
    if portfolio and portfolio.position:
        # Check SL/Target
        sl_target_status = portfolio.check_sl_target(current_price)
        if sl_target_status:
            return "SELL"
        
        # Check time (market close)
        if not is_time_ok(timestamp):
            return "SELL"
        
        # Fast EMA < Slow EMA
        if current_fast_ema < current_slow_ema:
            return "SELL"
        
        # Price < VWAP
        if current_price < current_vwap:
            return "SELL"
    
    # BUY conditions (only if we don't have a position)
    if portfolio is None or not portfolio.position:
        # Check time
        if not is_time_ok(timestamp):
            return "HOLD"
        
        # Price > VWAP
        if current_price <= current_vwap:
            return "HOLD"
        
        # Fast EMA > Slow EMA
        if current_fast_ema <= current_slow_ema:
            return "HOLD"
        
        # Volume > 20-period avg
        if current_volume <= current_volume_avg:
            return "HOLD"
        
        # All BUY conditions met
        return "BUY"
    
    return "HOLD"

def generate_signal_from_row(df, row_index, portfolio=None, timestamp=None):
    """
    Generate trading signal from pre-calculated indicators at a specific row index.
    
    This function is optimized for backtesting - it reads pre-calculated indicator
    values instead of recalculating them. Use this when you've already calculated
    indicators on the full DataFrame.
    
    Args:
        df: DataFrame with pre-calculated indicators (fast_ema, slow_ema, vwap, volume_avg)
        row_index: Index of the row to evaluate (integer position)
        portfolio: Portfolio object to check SL/Target
        timestamp: Optional timestamp for backtesting
    
    Returns:
        str: "BUY", "SELL", or "HOLD"
    """
    # Read values from pre-calculated columns (no mutation, only reading)
    current_price = df["Close"].iloc[row_index]
    current_vwap = df["vwap"].iloc[row_index]
    current_fast_ema = df["fast_ema"].iloc[row_index]
    current_slow_ema = df["slow_ema"].iloc[row_index]
    current_volume = df["Volume"].iloc[row_index]
    current_volume_avg = df["volume_avg"].iloc[row_index]
    
    # Check if we have valid indicator values
    if pd.isna(current_fast_ema) or pd.isna(current_slow_ema) or pd.isna(current_vwap) or pd.isna(current_volume_avg):
        return "HOLD"
    
    # SELL conditions (check first if we have a position)
    if portfolio and portfolio.position:
        # Check SL/Target
        sl_target_status = portfolio.check_sl_target(current_price)
        if sl_target_status:
            return "SELL"
        
        # Check time (market close)
        if not is_time_ok(timestamp):
            return "SELL"
        
        # Fast EMA < Slow EMA
        if current_fast_ema > current_slow_ema:
            return "HOLD"
        
        # Price < VWAP
        if current_price > current_vwap:
            return "HOLD"
        return "SELL"
    
    # BUY conditions (only if we don't have a position)
    if portfolio is None or not portfolio.position:
        # Check time
        if not is_time_ok(timestamp):
            return "HOLD"
        
        # Price > VWAP
        if current_price <= current_vwap:
            return "HOLD"
        
        # Fast EMA > Slow EMA
        if current_fast_ema <= current_slow_ema:
            return "HOLD"
        
        # Volume > 20-period avg
        if current_volume <= current_volume_avg:
            return "HOLD"
        
        # All BUY conditions met
        return "BUY"
    
    return "HOLD"

