from pathlib import Path
import pandas as pd
import yfinance as yf

ROOT = Path(__file__).parent
OUT = ROOT / "outputs"
# Symbols renamed or restructured after Jan 2024; the first with data wins.
ALIASES = {"TATAMOTORS": ["TMPV", "TATAMOTORS"], "ZOMATO": ["ETERNAL", "ZOMATO"],
           "LTIM": ["LTIM", "LTM"]}

def load(refresh=False):
    OUT.mkdir(exist_ok=True)
    cache = OUT / "prices.pkl"
    names = pd.read_csv(ROOT / "universe.csv").symbol.tolist()
    if refresh or not cache.exists():
        tickers = [a + ".NS" for n in names for a in ALIASES.get(n, [n])]
        raw = yf.download(tickers + ["^CNX100"], start="2018-01-01", end="2026-01-01",
                          auto_adjust=True, progress=True)
        raw.to_pickle(cache)
    raw = pd.read_pickle(cache)
    close, volume, missing = {}, {}, []
    for n in names:
        for a in ALIASES.get(n, [n]):
            t = a + ".NS"
            if t in raw["Close"] and raw["Close"][t].notna().any():
                close[n], volume[n] = raw["Close"][t], raw["Volume"][t]
                break
        else:
            missing.append(n)
    print("Loaded", len(close), "stocks. Missing:", missing)
    if len(close) < 80:
        raise SystemExit("Under 80 stocks downloaded. Retry with: python run.py --refresh")
    close, volume = pd.DataFrame(close), pd.DataFrame(volume)
    days = close.count(axis=1) >= 50          # drop holiday/partial rows
    close, volume = close[days], volume[days].replace(0, float("nan"))
    moves = close.pct_change(fill_method=None).stack()
    moves[moves.abs() > 0.3].to_csv(OUT / "large_moves.csv")
    index = raw["Close"].get("^CNX100")
    return close, volume, None if index is None else index.reindex(close.index), missing
