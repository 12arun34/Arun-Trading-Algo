from broker.angelone import get_broker

def get_ltp(exchange, symbol, token):
    broker = get_broker()
    data = broker.ltpData(exchange, symbol, token)
    return float(data["data"]["ltp"])
