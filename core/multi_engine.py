# core/multi_engine.py
from core.engine import run_engine

def scan_assets(asset_list):

    signals = []

    for asset in asset_list:
        df, signal, confidence = run_engine(asset["symbol"])

        signals.append({
            "symbol": asset["symbol"],
            "signal": signal,
            "confidence": confidence
        })

    return signals