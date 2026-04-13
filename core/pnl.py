# core/pnl.py
import pandas as pd
import os
from pathlib import Path

from data.crypto_data import fetch_crypto

# Define trades file path - use absolute path from project root
PROJECT_ROOT = Path(__file__).parent.parent
TRADES_FILE = PROJECT_ROOT / "trades.csv"

def _ensure_trades_file():
    """Ensure trades.csv exists with proper schema"""
    try:
        # Create parent directory if it doesn't exist
        TRADES_FILE.parent.mkdir(parents=True, exist_ok=True)
        
        if not TRADES_FILE.exists():
            df = pd.DataFrame(columns=['symbol', 'action', 'quantity', 'price', 'timestamp'])
            df.to_csv(str(TRADES_FILE), index=False)
            print(f"Created {TRADES_FILE}")
        return str(TRADES_FILE)
    except Exception as e:
        print(f"Warning: Could not create trades file: {str(e)}")
        return None

def compute_positions():
    """Compute current positions from trading history"""
    try:
        # Ensure trades file exists and get its path
        trades_path = _ensure_trades_file()
        
        # If file creation failed, return empty
        if trades_path is None:
            return {}
        
        # Convert Path to string for pandas
        trades_path = str(trades_path)
        
        # Try to read trades
        if not os.path.isfile(trades_path):
            return {}
        
        df = pd.read_csv(trades_path)
        
        if df.empty:
            return {}  # No positions if no trades

        positions = {}

        for symbol in df['symbol'].unique():
            trades = df[df['symbol'] == symbol]

            qty = 0
            cost = 0

            for _, t in trades.iterrows():
                if t['action'] == "buy":
                    qty += t['quantity']
                    cost += t['price'] * t['quantity']

                elif t['action'] == "sell":
                    qty -= t['quantity']
                    cost -= t['price'] * t['quantity']

            positions[symbol] = {
                "quantity": qty,
                "cost": cost
            }

        return positions
    
    except FileNotFoundError as e:
        print(f"Warning: Could not find trades file at {TRADES_FILE}: {str(e)}")
        return {}
    except Exception as e:
        print(f"Error computing positions: {str(e)}")
        return {}

def compute_pnl(positions, latest_prices):
    """Compute PnL for positions with error handling"""
    pnl_data = []

    for symbol, pos in positions.items():
        # Skip if price fetch failed
        if symbol not in latest_prices or latest_prices[symbol] is None:
            continue
        
        market_value = pos["quantity"] * latest_prices[symbol]

        pnl = market_value - pos["cost"]

        pnl_data.append({
            "symbol": symbol,
            "quantity": pos["quantity"],
            "cost": pos["cost"],
            "market_value": market_value,
            "pnl": pnl
        })

    return pd.DataFrame(pnl_data) if pnl_data else pd.DataFrame()


def get_latest_prices(assets):
    """Get latest prices for assets with error handling"""
    if not assets:
        return {}
    
    prices = {}
    
    for asset in assets:
        try:
            # Handle both dict and string asset formats
            symbol = asset["symbol"] if isinstance(asset, dict) else asset
            df = fetch_crypto(symbol)
            if df is not None and not df.empty:
                prices[symbol] = df['close'].iloc[-1]
        except Exception as e:
            # Log error but continue with other assets
            print(f"Warning: Could not fetch price for {asset}: {str(e)}")
            prices[symbol] = None  # Use None for failed fetches
    
    return prices

