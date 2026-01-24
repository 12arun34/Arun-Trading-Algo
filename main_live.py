from broker.angelone import angel_login
from data.historical import fetch_historical
from strategy.vwap_ema_strategy import generate_signal
from execution.order_manager import place_order
from portfolio.portfolio_manager import Portfolio
from utils.token_fetcher import get_token
from config.settings import *

angel_login()
portfolio = Portfolio()

market_data = fetch_historical(SYMBOL)
print(market_data)

signal = generate_signal(market_data, portfolio)
print('signal: ', signal)

try:
    symbol = f"{SYMBOL}-EQ"
    token = get_token(symbol, EXCHANGE)
    print(f'Token for {symbol}: {token}')
    if signal == "BUY" and portfolio.position is None:
        response = place_order(symbol, token, "BUY", QTY)
        if response and response.get('status'):
            current_price = market_data["Close"].iloc[-1]
            portfolio.update("BUY", current_price)
            portfolio.set_stop_loss_target(current_price, STOP_LOSS_PERCENT, TARGET_PERCENT)
            print('Order placed successfully.')
            print('response: ', response)
            print(f'Entry Price: {current_price:.2f}, SL: {portfolio.stop_loss:.2f}, Target: {portfolio.target:.2f}')
        else:
            print('Order failed:', response)
    
    elif signal == "SELL" and portfolio.position:
        response = place_order(symbol, token, "SELL", QTY)
        if response and response.get('status'):
            portfolio.update("SELL")
            print('Order placed successfully.')
            print('response: ', response)
        else:
            print('Order failed:', response)

except ValueError as e:
    print(f'Error fetching token: {e}')
except Exception as e:
    print(f'Error: {e}')



# if signal == "BUY" and portfolio.position is None:
#     response = place_order(obj, SYMBOL, "TOKEN_HERE", "BUY", QTY)
#     print('response: ', response)
#     portfolio.update("BUY")

# elif signal == "SELL" and portfolio.position:
#     response = place_order(obj, SYMBOL, "TOKEN_HERE", "SELL", QTY)
#     print('response: ', response)
#     portfolio.update("SELL")
