# strategy/strategy.py
def generate_signal(df, model):
    latest = df.iloc[-1:]
    prediction = model.predict(latest[['returns','ma_10','ma_50','rsi']])[0]

    rsi = latest['rsi'].values[0]

    if prediction == 1 and rsi < 70:
        return "buy"
    elif prediction == 0 and rsi > 30:
        return "sell"
    else:
        return "hold"
    

    # risk/risk_manager.py

MAX_DAILY_LOSS = -0.05
MAX_TRADE_SIZE = 0.2

daily_pnl = 0



def can_trade(amount, capital):
    if amount > capital * MAX_TRADE_SIZE:
        return False

    if daily_pnl < MAX_DAILY_LOSS * capital:
        return False

    return True



