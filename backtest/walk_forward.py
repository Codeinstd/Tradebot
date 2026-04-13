# backtest/walk_forward.py
import pandas as pd
from models.xgb_model import train_xgb_model
from strategy.xgb_strategy import generate_signal_xgb

def walk_forward_test(df, features, train_size=500, test_size=100):

    results = []

    for start in range(0, len(df) - train_size - test_size, test_size):

        train = df.iloc[start:start+train_size]
        test = df.iloc[start+train_size:start+train_size+test_size]

        # Train model
        model, _ = train_xgb_model(train)

        for i in range(len(test)-1):

            current = test.iloc[:i+1]
            next_row = test.iloc[i+1]

            signal, confidence = generate_signal_xgb(current, model, features)

            # Simulated return
            price_now = current['close'].iloc[-1]
            price_next = next_row['close']

            if signal == "buy":
                ret = (price_next - price_now) / price_now
            elif signal == "sell":
                ret = (price_now - price_next) / price_now
            else:
                ret = 0

            results.append({
    "time": next_row['time'],
    "signal": signal,
    "confidence": confidence,
    "return": ret,
    "price": price_now
})

    return pd.DataFrame(results)

