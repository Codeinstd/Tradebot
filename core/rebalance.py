# core/rebalance.py
import pandas as pd
from datetime import datetime


def calculate_allocation_drift(current_weights, target_weights):
    """Calculate drift between current and target allocations"""
    max_drift = 0
    for symbol in target_weights:
        current = current_weights.get(symbol, 0)
        target = target_weights[symbol]
        drift = abs(target - current)
        max_drift = max(max_drift, drift)
    return max_drift


def check_signal_change(old_signals, new_signals):
    """Check if new trading signals have arrived"""
    if not old_signals or not new_signals:
        return False
    
    # Compare signal counts or content
    if len(old_signals) != len(new_signals):
        return True
    
    # Compare signal details
    for i, sig in enumerate(new_signals):
        if i >= len(old_signals) or sig != old_signals[i]:
            return True
    
    return False


def should_rebalance(current_weights, target_weights, old_signals, new_signals, drift_threshold=0.05):
    """Determine if portfolio should be rebalanced
    
    Rebalance triggers:
    1. Allocation drift exceeds threshold
    2. New signals have arrived
    """
    # Check condition 1: Allocation drift
    drift = calculate_allocation_drift(current_weights, target_weights)
    if drift > drift_threshold:
        return True, f"Allocation drift {drift:.2%} exceeds threshold {drift_threshold:.2%}"
    
    # Check condition 2: New signals
    if check_signal_change(old_signals, new_signals):
        return True, "New trading signals detected"
    
    return False, "No rebalancing needed"


def rebalance_portfolio(current_weights, target_weights, threshold=0.05, trading_fee=10):
    """Rebalance portfolio by calculating needed adjustments
    
    Args:
        current_weights: Current asset weights
        target_weights: Target asset weights
        threshold: Minimum weight difference to trigger rebalance
        trading_fee: Trading fee per transaction (default $10)
    """
    actions = []

    for symbol in target_weights:

        current = current_weights.get(symbol, 0)
        target = target_weights[symbol]

        diff = target - current

        if abs(diff) > threshold:
            
            # Skip if adjustment would be consumed by trading fees
            # Assume trading fee applies to the adjustment amount
            if abs(diff) < (trading_fee / 100):  # If adjustment is less than fee as % of capital
                continue

            if diff > 0:
                action = "buy"
            else:
                action = "sell"

            actions.append({
                "symbol": symbol,
                "action": action,
                "adjustment": diff
            })

    return actions


def compute_trade_amounts(actions, total_capital, min_trade_size=50, trading_fee=10):
    """Compute trade amounts and filter by profitability
    
    Args:
        actions: List of rebalancing actions
        total_capital: Total portfolio capital
        min_trade_size: Minimum trade amount (default $50)
        trading_fee: Trading fee per transaction (default $10)
    """
    trades = []

    for a in actions:
        amount = abs(a["adjustment"]) * total_capital
        
        # Skip trades below minimum threshold
        if amount < min_trade_size:
            continue
        
        # Skip trades where the amount is less than trading fee
        # (trade profit < fee, not profitable to execute)
        if amount < trading_fee:
            continue

        trades.append({
            "symbol": a["symbol"],
            "action": a["action"],
            "capital": amount
        })

    return trades


from execution.router import execute_trade


def execute_rebalance(trades, reason="Manual rebalance"):
    """Execute rebalancing trades with logging
    
    Args:
        trades: List of trade orders to execute
        reason: Reason for rebalancing (for logging)
    """
    if not trades:
        print("⚠️ No rebalancing trades to execute (may be below minimum trade size)")
        return
    
    print(f"\n🔄 REBALANCING TRIGGERED: {reason}")
    print(f"Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"Number of trades: {len(trades)}\n")
    
    for i, trade in enumerate(trades, 1):
        print(f"Trade {i}/{len(trades)}: {trade['action'].upper()} {trade['symbol']} | Capital: ${trade['capital']:.2f}")
        execute_trade(
            asset_type="crypto",  # adapt
            signal=trade["action"],
            symbol=trade["symbol"],
            amount=trade["capital"]
        )
    
    # Log rebalancing event
    rebalance_log = pd.DataFrame([{
        "timestamp": datetime.now(),
        "reason": reason,
        "trades_count": len(trades),
        "status": "completed"
    }])
    
    # Append to rebalance history
    try:
        history = pd.read_csv("rebalance_history.csv")
        history = pd.concat([history, rebalance_log], ignore_index=True)
    except FileNotFoundError:
        history = rebalance_log
    
    history.to_csv("rebalance_history.csv", index=False)
    print(f"✅ Rebalancing completed\n")


import pandas as pd

rebalance_df = pd.DataFrame(trades)
st.subheader("Rebalancing Actions")
st.dataframe(rebalance_df)


MAX_REBALANCES_PER_DAY = 5


