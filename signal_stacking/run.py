import json, sys
import numpy as np
import pandas as pd
from data import load, OUT
from signals import raw_signals, normalize
from stacking import daily_ic, equal_weight, ic_weighted, ml_stack

START, TOP, HOLD, COST = "2020-01-01", 10, 5, 0.002   # COST per rupee traded
RANDOM_RUNS = 200

def backtest(score, ret):
    """Long-only Top 10, five overlapping tranches, traded at the next day's close."""
    pick = score.rank(axis=1, ascending=False, method="first") <= TOP
    w = pick.div(pick.sum(axis=1).replace(0, np.nan), axis=0).fillna(0)
    pos = w.rolling(HOLD, min_periods=1).mean().shift(2).fillna(0)
    gross = (pos * ret.fillna(0)).sum(axis=1)
    traded = pos.diff().abs().sum(axis=1)
    return (gross - traded * COST)[START:], gross[START:], traded[START:]

def sharpe(r):
    return r.mean() / r.std() * np.sqrt(252)

def perf(net, gross=None, traded=None):
    eq = (1 + net).cumprod()
    peak = eq.cummax().clip(lower=1)
    return {"sharpe": sharpe(net),
            "gross_sharpe": sharpe(net if gross is None else gross),
            "annual_return": eq.iloc[-1] ** (252 / len(eq)) - 1,
            "max_drawdown": (eq / peak - 1).min(),
            "turnover": None if traded is None else traded.mean() / 2 * 252}

def ic_stats(score, fwd):
    ic = daily_ic(score, fwd)[START:].dropna()
    return {"ic_mean": ic.mean(), "ic_std": ic.std(), "ic_ir": ic.mean() / ic.std(),
            "t_stat": ic.mean() / ic.std() * np.sqrt(len(ic) / 5),
            "positive_months": (ic.resample("MS").mean().dropna() > 0).mean()}

def main():
    close, volume, index, missing = load("--refresh" in sys.argv)
    ret = close.pct_change(fill_method=None)
    fwd = {h: close.shift(-h) / close - 1 for h in (1, 5, 10, 20)}
    z = {k: normalize(v, close.notna()) for k, v in raw_signals(close, volume).items()}
    stacks = {"equal_weight": equal_weight(z)}
    stacks["ic_weighted"], weights = ic_weighted(z, fwd[5])
    print("Training ML stackers...")
    stacks.update(ml_stack(z, fwd[5], START))
    scores = {**z, **stacks}

    metrics, equity, decay = {}, {}, {}
    for name, s in scores.items():
        net, gross, traded = backtest(s, ret)
        kind = "stack" if name in stacks else "signal"
        metrics[name] = {"type": kind, **ic_stats(s, fwd[5]), **perf(net, gross, traded)}
        decay[name] = {h: daily_ic(s, f)[START:].mean() for h, f in fwd.items()}
        equity[name] = (1 + net).cumprod()

    ew = ret.mean(axis=1)[START:]
    if index is not None and index[START:].notna().mean() > 0.95:
        cap, cap_name = index.ffill().pct_change(fill_method=None)[START:].fillna(0), "nifty100_cap_index"
    else:   # approximation using today's share counts
        import yfinance as yf
        from data import ALIASES
        shares = {n: yf.Ticker(ALIASES.get(n, [n])[0] + ".NS").fast_info["shares"] for n in close}
        mcap = (close * pd.Series(shares)).shift(1).where(ret.notna())
        cap = (ret * mcap.div(mcap.sum(axis=1), axis=0)).sum(axis=1)[START:]
        cap_name = "nifty100_cap_approx"
    for name, r in (("nifty100_equal_weight", ew), (cap_name, cap)):
        metrics[name] = {"type": "benchmark", **perf(r)}
        equity[name] = (1 + r).cumprod()

    print("Simulating random portfolios...")
    rng = np.random.default_rng(42)
    mask = stacks["equal_weight"].notna()
    runs = []
    for _ in range(RANDOM_RUNS):
        noise = pd.DataFrame(rng.random(close.shape), close.index, close.columns).where(mask)
        net, gross, traded = backtest(noise, ret)
        runs.append((perf(net, gross, traded), net))
    runs.sort(key=lambda x: x[0]["sharpe"])
    mid, mid_net = runs[len(runs) // 2]
    metrics["random_top10_median"] = {"type": "benchmark", **mid}
    equity["random_top10_median"] = (1 + mid_net).cumprod()
    random_sharpes = np.array([p["sharpe"] for p, _ in runs])
    for name in scores:
        metrics[name]["beats_random"] = (metrics[name]["sharpe"] > random_sharpes).mean()

    corr = pd.DataFrame({a: {b: daily_ic(z[a], z[b])[START:].mean() for b in z} for a in z})

    table = pd.DataFrame(metrics).T
    table.to_csv(OUT / "metrics.csv")
    pd.DataFrame(decay).T.to_csv(OUT / "ic_decay.csv")
    corr.to_csv(OUT / "signal_correlation.csv")
    pd.DataFrame(equity).to_csv(OUT / "equity.csv")
    weights[START:].to_csv(OUT / "ic_weights.csv")
    pd.to_pickle({k: v[START:] for k, v in scores.items()}, OUT / "scores.pkl")
    ranks = []
    for name, s in stacks.items():
        long = s[START:].stack().dropna().rename("score").reset_index()
        long.columns = ["date", "symbol", "score"]
        long["rank"] = long.groupby("date").score.rank(ascending=False, method="first").astype(int)
        ranks.append(long.assign(method=name))
    pd.concat(ranks).sort_values(["date", "method", "rank"]).to_csv(OUT / "daily_rankings.csv", index=False)

    result = {"metrics": json.loads(table.to_json(orient="index")),
              "decay": json.loads(pd.DataFrame(decay).to_json()),
              "correlation": json.loads(corr.to_json(orient="index")),
              "equity": json.loads(pd.DataFrame(equity).resample("W").last().to_json(orient="split", date_format="iso")),
              "ic_monthly": {k: {str(d)[:7]: None if pd.isna(x) else round(float(x), 4)
                                 for d, x in daily_ic(v, fwd[5])[START:].resample("MS").mean().items()}
                             for k, v in scores.items()},
              "random_sharpes": [round(float(x), 3) for x in random_sharpes],
              "dates": [str(d.date()) for d in close[START:].index],
              "missing": missing}
    (OUT / "results.json").write_text(json.dumps(result))
    print(table.to_string())
    print("Done. Start the dashboard with: python app.py")

if __name__ == "__main__":
    main()
