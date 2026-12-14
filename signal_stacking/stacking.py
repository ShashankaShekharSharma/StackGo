import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.linear_model import Ridge

PURGE = 6   # 5-day label + 1, so no training label overlaps the prediction date

def daily_ic(score, fwd):
    ok = score.notna() & fwd.notna()
    ic = score.where(ok).rank(axis=1).corrwith(fwd.where(ok).rank(axis=1), axis=1)
    return ic.where(ok.sum(axis=1) >= 30)

def _enough(z):
    return sum(v.notna().astype(int) for v in z.values()) >= 4

def equal_weight(z):
    total = sum(v.fillna(0) for v in z.values())
    count = sum(v.notna().astype(int) for v in z.values())
    return (total / count).where(_enough(z))

def ic_weighted(z, fwd5):
    """Weights = trailing 1-year mean IC, lagged so only realised returns are used."""
    ic = pd.DataFrame({k: daily_ic(v, fwd5) for k, v in z.items()})
    w = ic.rolling(252, min_periods=126).mean().shift(PURGE)
    w = w.div(w.abs().sum(axis=1), axis=0)
    score = sum(v.fillna(0).mul(w[k], axis=0) for k, v in z.items())
    score = score.where(_enough(z))
    score[~w.notna().all(axis=1)] = np.nan
    return score, w

def ml_stack(z, fwd5, start):
    """Walk-forward: refit each quarter on the previous 3 years."""
    dates, stocks = fwd5.index, fwd5.columns
    X = np.stack([v.fillna(0).to_numpy() for v in z.values()], axis=2)
    y = (fwd5.rank(axis=1, pct=True) - 0.5).to_numpy()
    ok = _enough(z).to_numpy()
    models = {
        "ml_ridge": lambda: Ridge(alpha=100.0),
        "ml_boosting": lambda: HistGradientBoostingRegressor(
            max_depth=3, learning_rate=0.03, max_iter=150,
            min_samples_leaf=500, early_stopping=False, random_state=42),
    }
    pred = {k: np.full(y.shape, np.nan) for k in models}
    test = np.where(dates >= start)[0]
    quarters = dates[test].to_period("Q")
    for q in quarters.unique():
        idx = test[quarters == q]
        train = slice(max(0, idx[0] - PURGE - 756), idx[0] - PURGE)
        m = ok[train] & ~np.isnan(y[train])
        for name, make in models.items():
            model = make().fit(X[train][m], y[train][m])
            block = np.full(ok[idx].shape, np.nan)
            block[ok[idx]] = model.predict(X[idx][ok[idx]])
            pred[name][idx] = block
    return {k: pd.DataFrame(p, index=dates, columns=stocks) for k, p in pred.items()}
