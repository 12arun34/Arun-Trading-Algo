from SmartApi import SmartConnect
from config.credentials import *
import pyotp

totp = pyotp.TOTP(TOTP_SECRET)
otp = totp.now()

_broker = None
def angel_login():
    print('Angel_one login started ...')
    broker = SmartConnect(api_key=API_KEY)
    session = broker.generateSession(CLIENT_ID, PASSWORD, otp)
    response = broker.getProfile(session["data"]["refreshToken"])
    print(response)

    print('Angel_one login completed.')
    
    return broker

def get_broker():
    global _broker
    if _broker is None:
        _broker = angel_login()
    return _broker