"""Daily closes (dividend-adjusted) from Yahoo Finance's public chart API."""
import json
import urllib.request

import pandas as pd

URL = "https://query1.finance.yahoo.com/v8/finance/chart/{sym}?range={rng}&interval=1d&events=div%2Csplit"


def daily_closes(symbol: str, rng: str = "max") -> pd.Series:
    req = urllib.request.Request(URL.format(sym=symbol, rng=rng), headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=30) as r:
        res = json.load(r)["chart"]["result"][0]
    ind = res["indicators"]
    closes = (ind.get("adjclose") or [{}])[0].get("adjclose") or ind["quote"][0]["close"]
    idx = pd.to_datetime(res["timestamp"], unit="s").normalize()
    s = pd.Series(closes, index=idx, name=symbol, dtype=float).dropna()
    return s[~s.index.duplicated(keep="last")]
