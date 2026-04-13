# core/allocation.py

def allocate_capital(signals, total_capital):

    # Filter tradable signals
    active = [s for s in signals if s['signal'] != "hold"]

    if not active:
        return []

    # Normalize confidence
    total_conf = sum(s['confidence'] for s in active)

    allocations = []

    for s in active:
        weight = s['confidence'] / total_conf
        capital = weight * total_capital

        allocations.append({
            "symbol": s['symbol'],
            "signal": s['signal'],
            "capital": capital,
            "confidence": s['confidence']
        })

    return allocations

# core/allocation.py

def adjust_for_correlation(allocations, corr_matrix, threshold=0.7):

    adjusted = []

    for a in allocations:

        penalty = 0

        for b in allocations:

            if a["symbol"] != b["symbol"]:

                corr = corr_matrix.loc[a["symbol"], b["symbol"]]

                if corr > threshold:
                    penalty += corr * b["confidence"]

        adjusted_weight = a["confidence"] - penalty

        adjusted.append({
            **a,
            "adjusted_weight": max(adjusted_weight, 0.01)
        })

    return adjusted


def normalize_allocation(adjusted, total_capital):

    total_weight = sum(a["adjusted_weight"] for a in adjusted)

    final = []

    for a in adjusted:

        capital = (a["adjusted_weight"] / total_weight) * total_capital

        final.append({
            **a,
            "final_capital": capital
        })

    return final


def smart_allocate(signals, price_data_dict, total_capital):

    corr_matrix = build_correlation_matrix(price_data_dict)

    base_alloc = allocate_capital(signals, total_capital)

    adjusted = adjust_for_correlation(base_alloc, corr_matrix)

    final = normalize_allocation(adjusted, total_capital)

    return final


target_allocations = [
    {"symbol": "BTC/USDT", "final_capital": 4000},
    {"symbol": "ETH/USDT", "final_capital": 3000},
    {"symbol": "AAPL", "final_capital": 3000}
]

def target_weights(allocations, total_capital):
    return {
        a["symbol"]: a["final_capital"] / total_capital
        for a in allocations
    }

