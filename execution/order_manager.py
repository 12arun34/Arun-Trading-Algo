from broker.angelone import get_broker

def place_order(symbol, token, side, qty):
    broker = get_broker()
    print('Placing order ...')
    orderparams = {
        "variety": "NORMAL",
        "tradingsymbol": symbol,
        "symboltoken": token,
        "transactiontype": side,
        "exchange": "NSE",
        "ordertype": "MARKET",
        "producttype": "INTRADAY",
        "duration": "DAY",
        "quantity": qty
    }
    
    response = broker.placeOrder(orderparams)
    return response
