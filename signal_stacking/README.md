# Signal stacking engine: Nifty 100

## Run (Python 3.10+)
    pip install -r requirements.txt
    python run.py            # downloads data, backtests, writes outputs/
    python app.py            # open http://127.0.0.1:5000
Use `python run.py --refresh` to download again.

## Method
- Signals: 6-month momentum (skip 1 month), 5-day reversal, 20-day low volatility,
  volume surge, 52-week-high proximity, 14-day RSI reversal. Edit `signals.py`.
- Normalisation: daily cross-sectional rank, then z-score.
- Stacking: equal weight; trailing 252-day IC weighted; Ridge and gradient boosting
  (walk-forward, quarterly refit, 3-year window, 6-day purge).
- Data from 2018; all results are compared on 2020-2025 (earlier data is warm-up/training).
- Portfolio: long-only Top 10, five overlapping 5-day tranches, traded at next close,
  20 bps per rupee traded. Sharpe uses a zero risk-free rate.
- IC is daily Spearman; IC IR is mean/std, not annualised. The t-stat adjusts
  roughly for overlapping 5-day returns.

## Outputs
metrics.csv, ic_decay.csv, signal_correlation.csv, daily_rankings.csv,
equity.csv, ic_weights.csv, large_moves.csv

## Read before trusting the numbers
- **Survivorship bias remains.** A Jan 2024 list applied to 2018 keeps only stocks
  that had survived or grown into the index. Absolute returns are flattered.
  Point-in-time membership is the fix (v2).
- `universe.csv` was typed from memory. Check it against NSE's Jan 2024 list.
- ^CNX100 is a price index (no dividends), while stock prices are dividend-adjusted.
  If Yahoo's history is incomplete, a current-share-count approximation is used.
- Inspect large_moves.csv: demergers (e.g. Tata Motors) can look like crashes.
- Turnover ignores intraday weight drift. Research tool, not investment advice.
