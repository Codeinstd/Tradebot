# risk/limits.py

MAX_DAILY_LOSS = -0.05   # -5%
MAX_TRADES_PER_DAY = 10
MAX_PER_TRADE = 0.2

daily_loss = 0
trade_count = 0

def can_trade(pnl):
    global daily_loss, trade_count

    if pnl < MAX_DAILY_LOSS:
        return False

    if trade_count >= MAX_TRADES_PER_DAY:
        return False

    return True

def record_trade(pnl_change):
    global daily_loss, trade_count
    daily_loss += pnl_change
    trade_count += 1