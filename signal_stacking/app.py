import json
from functools import lru_cache
import pandas as pd
from flask import Flask, jsonify, request, send_file
from data import OUT, load

app = Flask(__name__)

@lru_cache
def scores():
    return pd.read_pickle(OUT / "scores.pkl")

@lru_cache
def prices():
    return load()[0]

@app.get("/")
def home():
    return send_file("templates/index.html")

@app.get("/api/results")
def results():
    f = OUT / "results.json"
    data = json.loads(f.read_text()) if f.exists() else {}
    if "ic_monthly" not in data:
        return jsonify(error="No current results. Run: python run.py, then restart app.py"), 404
    return jsonify(data)

def num(x, d=2):
    return None if pd.isna(x) else round(float(x), d)

@app.get("/api/rank")
def rank():
    s = scores().get(request.args.get("method"))
    date = pd.to_datetime(request.args.get("date"), errors="coerce")
    if s is None or date not in s.index:
        return jsonify(error="Choose a trading day in the test window"), 400
    i = s.index.get_loc(date)
    now = s.iloc[i].dropna().sort_values(ascending=False)
    before = s.iloc[max(i - 1, 0)].rank(ascending=False, method="first")
    px = prices().loc[:date]
    d1 = (px.iloc[-1] / px.iloc[-2] - 1) * 100
    d5 = (px.iloc[-1] / px.iloc[-6] - 1) * 100
    full = prices()
    j = full.index.get_loc(date)
    ahead = (full.iloc[j + 5] / full.iloc[j] - 1) * 100 if j + 5 < len(full) else full.iloc[j] * float("nan")
    return jsonify([{"next5": num(ahead[k]), "symbol": k, "score": num(v, 4), "last": num(px[k].iloc[-1]),
                     "d1": num(d1[k]), "d5": num(d5[k]), "move": num(before[k] - n, 0)}
                    for n, (k, v) in enumerate(now.items(), 1)])

@app.get("/api/stock")
def stock():
    sym = request.args.get("symbol", "").upper()
    s = scores().get(request.args.get("method"))
    if s is None or sym not in s:
        return jsonify(error="Unknown symbol"), 404
    ranks = s.rank(axis=1, ascending=False, method="first")[sym].loc[:request.args.get("date")].tail(250)
    px = prices()[sym].reindex(ranks.index)
    return jsonify(dates=[str(d.date()) for d in ranks.index],
                   price=[num(x) for x in px], rank=[num(x, 0) for x in ranks])

if __name__ == "__main__":
    app.run(port=5000)