# core/portfolio_trader.py
from execution.router import execute_trade

def execute_portfolio(allocations):

    for trade in allocations:

        amount = trade["capital"]

        execute_trade(
            asset_type="crypto",  # adapt per asset
            signal=trade["signal"],
            symbol=trade["symbol"],
            amount=amount
        )