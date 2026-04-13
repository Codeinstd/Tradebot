# strategy/xgb_strategy.py

def generate_signal_xgb(df, model, features):
    latest = df.iloc[-1:]

    probs = model.predict_proba(latest[features])[0]
    confidence = max(probs)

    if probs[1] > 0.6:
        return "buy", confidence
    elif probs[0] > 0.6:
        return "sell", confidence
    else:
        return "hold", confidence