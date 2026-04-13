# dashboard/performance.py
import numpy as np

def compute_metrics(df):

    df['equity'] = (1 + df['return']).cumprod()

    total_return = df['equity'].iloc[-1] - 1

    max_drawdown = (df['equity'].cummax() - df['equity']).max()

    win_rate = (df['return'] > 0).mean()

    avg_return = df['return'].mean()

    sharpe = (df['return'].mean() / df['return'].std()) * np.sqrt(252) if df['return'].std() != 0 else 0

    return {
        "Total Return": total_return,
        "Max Drawdown": max_drawdown,
        "Win Rate": win_rate,
        "Avg Return": avg_return,
        "Sharpe": sharpe
    }




