import pandas as pd
import numpy as np

def sma(series, period):
    """Simple Moving Average"""
    return series.rolling(window=period).mean()

def ema(series, period):
    """Exponential Moving Average"""
    return series.ewm(span=period, adjust=False).mean()

def vwap(df):
    """
    Volume Weighted Average Price (VWAP)
    Calculates VWAP per day (resets each day)
    """
    typical_price = (df['High'] + df['Low'] + df['Close']) / 3
    
    # Group by date to calculate VWAP per day
    if isinstance(df.index, pd.DatetimeIndex):
        df_copy = df.copy()
        df_copy['date'] = df_copy.index.date
        df_copy['typical_price'] = typical_price
        
        # Calculate cumulative sum per day
        df_copy['cum_price_volume'] = (df_copy['typical_price'] * df_copy['Volume']).groupby(df_copy['date']).cumsum()
        df_copy['cum_volume'] = df_copy['Volume'].groupby(df_copy['date']).cumsum()
        
        # Calculate VWAP per day
        vwap_values = df_copy['cum_price_volume'] / df_copy['cum_volume']
        return vwap_values
    else:
        # Fallback: calculate cumulative VWAP if no datetime index
        vwap = (typical_price * df['Volume']).cumsum() / df['Volume'].cumsum()
        return vwap

def volume_avg(volume_series, period=20):
    """Average volume over a period"""
    return volume_series.rolling(window=period).mean()
