# backtest/metrics.py
import numpy as np

def evaluate(results):

    results['equity'] = (1 + results['return']).cumprod()

    total_return = results['equity'].iloc[-1] - 1
    max_drawdown = (results['equity'].cummax() - results['equity']).max()
    win_rate = (results['return'] > 0).mean()

    return {
        "Total Return": total_return,
        "Max Drawdown": max_drawdown,
        "Win Rate": win_rate
    }