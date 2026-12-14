"""Six alpha signals. Higher value = expected to outperform. Past data only."""

def raw_signals(close, volume):
    ret = close.pct_change(fill_method=None)
    diff = close.diff()
    return {
        "momentum_6m": close.shift(21) / close.shift(126) - 1,
        "reversal_5d": -(close / close.shift(5) - 1),
        "low_vol_20d": -ret.rolling(20).std(),
        "volume_surge": volume.rolling(5).mean() / volume.rolling(60, min_periods=40).mean() - 1,
        "high_52w": close / close.rolling(252, min_periods=200).max(),
        "rsi_reversal": -(diff.clip(lower=0).rolling(14).mean() / diff.abs().rolling(14).mean()),
    }

def normalize(x, tradable):
    """Cross-sectional rank, then z-score (robust to outliers)."""
    r = x.where(tradable).rank(axis=1, pct=True)
    return r.sub(r.mean(axis=1), axis=0).div(r.std(axis=1), axis=0)
