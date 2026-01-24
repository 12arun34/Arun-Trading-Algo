import json
import pandas as pd
from pathlib import Path

_token_df = None

def load_token_master():
    global _token_df
    if _token_df is None:
        json_path = Path(__file__).parent.parent / "config" / "stocks_identity.json"
        with open(json_path, 'r') as f:
            data = json.load(f)
        _token_df = pd.DataFrame(data)
    return _token_df

def get_token(symbol, exchange="NSE"):
    df = load_token_master()
    result = df[
        (df["symbol"] == symbol) &
        (df["exch_seg"] == exchange)
    ]
    if len(result) == 0:
        raise ValueError(f"Token not found for symbol: {symbol} on exchange: {exchange}")
    
    token = result["token"].values[0]
    return str(token)

