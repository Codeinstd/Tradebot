# core/correlation.py
import pandas as pd

def build_correlation_matrix(price_data_dict):

    # price_data_dict = {
    #   "BTC/USDT": df,
    #   "ETH/USDT": df,
    #   "AAPL": df
    # }

    returns = pd.DataFrame()

    for symbol, df in price_data_dict.items():
        returns[symbol] = df['close'].pct_change()

    corr_matrix = returns.corr()

    return corr_matrix