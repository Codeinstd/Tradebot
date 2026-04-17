# dashboard/app.py
from asyncio.log import logger

import streamlit as st
import pandas as pd

from alerts import send_alert
from backtest.config.portfolio import ASSETS
from core import allocation
from core.allocation import target_weights
from core.retry import retry
from core.safe_run import safe_execute
from execution.router import execute_trade


st.set_page_config(page_title="Trade Botz", layout="wide")

st.title("TradeBot")

col1, col2 = st.columns([0.9, 0.1])
with col1:
    st.write("Live signals and market analysis")
with col2:
    if st.button("Refresh"):
        st.rerun()

import plotly.graph_objects as go
from data.crypto_data import fetch_crypto

try:
    df = fetch_crypto()
except Exception as e:
    st.error(f" Unable to fetch crypto data: {str(e)}")
    st.info("This could be a network connectivity issue with Binance API. Please try refreshing in a moment.")
    st.stop()

fig = go.Figure()

fig.add_trace(go.Scatter(x=df['time'], y=df['close'], name='Price'))

st.subheader("BTC/USDT Price")
st.plotly_chart(fig, use_container_width=True)

from features.indicators import add_indicators

df = add_indicators(df)

fig.add_trace(go.Scatter(x=df['time'], y=df['ma_10'], name='MA 10'))
fig.add_trace(go.Scatter(x=df['time'], y=df['ma_50'], name='MA 50'))

from models.model import train_model
from strategy.strategy import generate_signal

model = train_model(df)
signal = generate_signal(df, model)

st.metric("Current Signal", signal.upper())

confidence = model.predict_proba(
    df[['returns','ma_10','ma_50','rsi']].iloc[-1:]
)[0].max()

st.metric("Confidence", f"{confidence:.2f}")

# Confidence threshold check
if confidence < 0.65:
    st.warning("Trade skipped: Confidence below 0.65 threshold")
else:
    st.info(f"Trade ready at {confidence:.2%} confidence")

fig_rsi = go.Figure()

fig_rsi.add_trace(go.Scatter(x=df['time'], y=df['rsi'], name='RSI'))

st.subheader("RSI Indicator")
st.plotly_chart(fig_rsi, use_container_width=True)

# log signals
df_log = pd.DataFrame([{
    "time": df['time'].iloc[-1],
    "signal": signal,
    "confidence": confidence
}])

df_log.to_csv("signals.csv", mode='a', header=False, index=False)

history = pd.read_csv("signals.csv")

st.subheader("Signal History")
st.dataframe(history.tail(20))

asset = st.selectbox("Select Asset", ["BTC/USDT", "ETH/USDT", "AAPL", "TSLA"])

# dashboard/app.py
from core.engine import run_engine

df, signal, confidence = run_engine()

st.metric("Signal", signal.upper())
st.metric("Confidence", f"{confidence:.2f}")

# Confidence threshold check
if confidence < 0.65:
    st.warning("Trade skipped: Confidence below 0.65 threshold")
    st.stop()

if signal == "buy":
    st.success("BUY SIGNAL")
elif signal == "sell":
    st.error("SELL SIGNAL")
else:
    st.warning("HOLD")

# Backtesting section
from backtest.walk_forward import walk_forward_test
from backtest.metrics import evaluate
from features.indicators import add_advanced_indicators
from models.xgb_model import train_xgb_model

try:
    df_backtest = fetch_crypto()
    df_backtest = add_advanced_indicators(df_backtest)
    
    if len(df_backtest) < 700:  # train_size (500) + test_size (100) + buffer
        st.warning("Insufficient data for backtesting (need 700+ rows)")
    else:
        model_xgb, features = train_xgb_model(df_backtest)
        results = walk_forward_test(df_backtest, features)
        
        if results.empty or len(results) == 0:
            st.warning("No trades generated during backtesting")
        else:
            # Verify 'return' column exists before evaluation
            if 'return' not in results.columns:
                st.error("Backtest results missing 'return' column")
            else:
                metrics = evaluate(results)  # This modifies results to add 'equity' column
                
                st.subheader("Backtest Metrics")
                st.json(metrics)
                
                # Store results for later plotting
                st.session_state['backtest_results'] = results
except Exception as e:
    st.error(f"Backtesting error: {str(e)}")

feature_names = ['returns', 'ma_10', 'ma_50', 'rsi']
if 'model_xgb' in locals() and 'features' in locals():
    importance = model_xgb.feature_importances_
    # Ensure feature list matches importance array length
    if len(features) == len(importance):
        feat_imp = pd.DataFrame({
            "feature": features,
            "importance": importance
        }).sort_values(by="importance", ascending=False)
    else:
        feat_imp = pd.DataFrame({
            "feature": feature_names[:len(importance)],
            "importance": importance
        }).sort_values(by="importance", ascending=False)
    
    st.subheader("Feature Importance")
    st.dataframe(feat_imp)

import plotly.express as px

if 'backtest_results' in st.session_state:
    results_df = st.session_state['backtest_results']
    if isinstance(results_df, pd.DataFrame) and not results_df.empty and 'equity' in results_df.columns:
        fig = px.line(results_df, x="time", y="equity", title="Equity Curve")
        st.plotly_chart(fig, use_container_width=True)

col1, col2, col3, col4 = st.columns(4)

if 'backtest_results' in st.session_state:
    results_df = st.session_state['backtest_results']
    col1.metric("Total Return", f"{(results_df['equity'].iloc[-1] - 1)*100:.2f}%")
    max_dd = (results_df['equity'].cummax() - results_df['equity']).max()
    col2.metric("Max Drawdown", f"{max_dd*100:.2f}%")
    col3.metric("Win Rate", f"{(results_df['return'] > 0).mean()*100:.2f}%")
    col4.metric("Sharpe Ratio", f"{(results_df['return'].mean() / results_df['return'].std()):.2f}")
    
    # Drawdown chart
    results_df['drawdown'] = results_df['equity'].cummax() - results_df['equity']
    import plotly.express as px
    fig_dd = px.line(results_df, x="time", y="drawdown", title="Drawdown")
    st.plotly_chart(fig_dd, use_container_width=True)
    
    # Trade returns distribution
    fig_hist = px.histogram(results_df, x="return", nbins=50, title="Trade Returns Distribution")
    st.plotly_chart(fig_hist, use_container_width=True)
    
    # Confidence filter
    min_conf = st.slider("Minimum Confidence", 0.5, 0.9, 0.6)
    filtered = results_df[results_df['confidence'] >= min_conf]
    
    # Strategy performance summary
    total_return = results_df['equity'].iloc[-1] - 1
    if total_return > 0:
        st.success("Strategy is profitable")
    else:
        st.error("Strategy is losing")

# Trade allocation limits
MAX_TRADES = 3
if 'allocations' in locals() and allocation:
    allocations = allocation[:MAX_TRADES]

import pandas as pd

if 'allocations' in locals() and allocations:
    alloc_df = pd.DataFrame(allocations)
    
    # Risk management: reduce allocation for correlated assets
    def reduce_allocation(cluster, reduction_factor=0.5):
        """Reduce capital allocation for correlated assets"""
        for idx in cluster:
            if idx < len(alloc_df):
                alloc_df.loc[idx, 'capital'] *= reduction_factor
    
    # Identify and manage correlated clusters (example: assets below certain threshold)
    # This is a placeholder - replace with actual correlation clustering logic
    clusters = []
    for i, row in alloc_df.iterrows():
        # Example: group assets if they're correlated
        cluster = [i]  # Start with current asset
        for j in range(i+1, len(alloc_df)):
            # Add logic to detect correlation/similarity
            if j not in [item for sublist in clusters for item in sublist]:
                cluster.append(j)
        if len(cluster) > 1:
            clusters.append(cluster)
    
    # Apply reduction to large clusters
    for cluster in clusters:
        if len(cluster) > 2:
            reduce_allocation(cluster)
    
    st.subheader("Capital Allocation")
    st.dataframe(alloc_df)

    import plotly.express as px

    fig = px.pie(alloc_df, names='symbol', values='capital', title='Capital Allocation')
    st.plotly_chart(fig)

# Correlation analysis for allocated assets
if 'backtest_results' in st.session_state and 'allocations' in locals() and allocations:
    results_df = st.session_state['backtest_results']
    
    # Compute correlation matrix from results if multiple assets exist
    if 'symbol' in results_df.columns and len(results_df['symbol'].unique()) > 1:
        # Group by symbol and get returns
        symbol_data = results_df.groupby('symbol')['return'].apply(list).to_dict()
        
        # Create correlation matrix for allocated symbols
        import numpy as np
        allocated_symbols = [a.get('symbol', f'Asset_{i}') for i, a in enumerate(allocations)]
        corr_data = {}
        
        for sym in allocated_symbols:
            if sym in symbol_data:
                corr_data[sym] = symbol_data[sym]
        
        if len(corr_data) > 1:
            corr_df = pd.DataFrame(corr_data)
            corr_matrix = corr_df.corr()
            
            import plotly.express as px
            fig = px.imshow(corr_matrix,
                            text_auto=True,
                            title="Asset Correlation Matrix")
            st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("Correlation matrix requires multiple assets with trade data")
else:
    st.info("Run backtesting first to view correlation analysis")


def detect_clusters(corr_matrix, threshold=0.75):

    clusters = []

    assets = corr_matrix.columns

    for i in range(len(assets)):
        cluster = [assets[i]]

        for j in range(len(assets)):
            if i != j and corr_matrix.iloc[i, j] > threshold:
                cluster.append(assets[j])

        if len(cluster) > 1:
            clusters.append(set(cluster))

    return clusters

import plotly.express as px

# Compute current and target weights from allocations
if 'allocations' in locals() and allocations:
    # Compute current weights (from allocation dataframe)
    total_capital = alloc_df['capital'].sum() if 'alloc_df' in locals() else 1
    current_weights = {
        row['symbol']: row['capital'] / total_capital 
        for _, row in alloc_df.iterrows()
    }
    
    # Target weights (could be defined elsewhere, defaulting to equal weight)
    target_weights = {
        symbol: 1.0 / len(current_weights) 
        for symbol in current_weights.keys()
    }
    
    st.subheader("Allocation Comparison")
    col_curr, col_targ = st.columns(2)
    
    with col_curr:
        fig1 = px.pie(names=list(current_weights.keys()),
                      values=list(current_weights.values()),
                      title="Current Allocation")
        st.plotly_chart(fig1, use_container_width=True)
    
    with col_targ:
        fig2 = px.pie(names=list(target_weights.keys()),
                      values=list(target_weights.values()),
                      title="Target Allocation (Equal Weight)")
        st.plotly_chart(fig2, use_container_width=True)
else:
    st.info("Allocation data required to display weight comparison")


    # dashboard/app.py
from core.pnl import compute_positions, compute_pnl, get_latest_prices

# Initialize pnl_df to empty dataframe to avoid NameError
pnl_df = pd.DataFrame()

try:
    positions = compute_positions()
    
    if positions:
        prices = get_latest_prices(ASSETS)
        pnl_df = compute_pnl(positions, prices)
        
        if not pnl_df.empty:
            st.subheader("Live PnL Per Asset")
            st.dataframe(pnl_df)
        else:
            st.info("No PnL data available yet.")
    else:
        st.info("No positions yet. Execute trades to start tracking PnL.")
except Exception as e:
    st.error(f"PnL calculation error: {str(e)}")

import plotly.express as px

# Display correlation matrix if it was computed
if 'corr_matrix' in locals() and corr_matrix is not None:
    try:
        fig = px.imshow(corr_matrix,
                        text_auto=True,
                        title="Asset Correlation Matrix")
        st.plotly_chart(fig, use_container_width=True)
    except Exception as e:
        st.warning(f"Could not display correlation matrix: {str(e)}")
else:
    st.info("Correlation analysis requires backtesting data with multiple assets")

# Display PnL charts only if data is available
if not pnl_df.empty:
    fig = px.bar(
        pnl_df,
        x="symbol",
        y="pnl",
        title="PnL by Asset"
    )
    st.plotly_chart(fig, use_container_width=True)
    
    # Equity curve
    pnl_df_copy = pnl_df.copy()
    pnl_df_copy['equity'] = pnl_df_copy['market_value'].cumsum()
    
    fig_eq = px.line(pnl_df_copy, y="equity", title="Portfolio Equity")
    st.plotly_chart(fig_eq, use_container_width=True)
    
    # Best and worst performers
    best = pnl_df.loc[pnl_df['pnl'].idxmax()]
    worst = pnl_df.loc[pnl_df['pnl'].idxmin()]
    
    st.success(f"Best Asset: {best['symbol']} (${best['pnl']:.2f})")
    st.error(f"Worst Asset: {worst['symbol']} (${worst['pnl']:.2f})")
    
    # Loss alert
    if worst['pnl'] < -500:
        st.warning(f" Loss Alert: {worst['symbol']} losing heavily (${worst['pnl']:.2f})")
        try:
            from alerts import send_alert
            send_alert(f"Loss Alert: {worst['symbol']} losing ${abs(worst['pnl']):.2f}")
        except Exception as e:
            st.error(f"Could not send alert: {str(e)}")


            import streamlit as st

@st.cache_data(ttl=300)  # cache for 5 minutes
def get_data(symbol):
    return fetch_crypto(symbol)


if st.button("Run Analysis"):
    df = get_data(asset)


from streamlit_autorefresh import st_autorefresh

st_autorefresh(interval=5000, key="datarefresh")

from core.logger import get_logger
log = get_logger("engine")

log.info("Engine started")

safe_execute(execute_trade, ...)


LIVE_TRADING = False

if LIVE_TRADING:
    execute_trade(...)
else:
    logger.info("SIMULATED TRADE")
    


from dotenv import load_dotenv
import os

load_dotenv()

API_KEY = os.getenv("34045055")
API_SECRET = os.getenv("828ff804cf9498431156cdbe6f039127")
TELEGRAM_TOKEN = os.getenv("8780563115:AAHw9RyDfG")


logger.info("Bot heartbeat: running")