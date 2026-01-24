class Portfolio:
    def __init__(self):
        self.position = None
        self.entry_price = None
        self.stop_loss = None
        self.target = None
    
    def update(self, signal, entry_price=None):
        if signal == "BUY":
            self.position = "LONG"
            if entry_price is not None:
                self.entry_price = entry_price
        elif signal == "SELL":
            self.position = None
            self.entry_price = None
            self.stop_loss = None
            self.target = None
    
    def set_stop_loss_target(self, entry_price, stop_loss_percent, target_percent):
        """Set stop loss and target based on entry price"""
        self.entry_price = entry_price
        self.stop_loss = entry_price * (1 - stop_loss_percent / 100)
        self.target = entry_price * (1 + target_percent / 100)
    
    def check_sl_target(self, current_price):
        """Check if stop loss or target is hit"""
        if self.entry_price is None:
            return None
        
        if current_price <= self.stop_loss:
            return "STOP_LOSS"
        elif current_price >= self.target:
            return "TARGET"
        return None
