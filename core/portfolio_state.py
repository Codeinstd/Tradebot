# core/portfolio_state.py

portfolio = {
    "BTC/USDT": {"units": 0.5, "value": 15000},
    "ETH/USDT": {"units": 2, "value": 6000},
    "AAPL": {"units": 10, "value": 2000}
}

def get_total_value(portfolio):
    return sum(asset["value"] for asset in portfolio.values())

def compute_weights(portfolio):
    total = get_total_value(portfolio)

    weights = {}
    for symbol, data in portfolio.items():
        weights[symbol] = data["value"] / total

    return weights