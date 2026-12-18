"""Daily closes (dividend-adjusted) from Yahoo Finance's public chart API."""
import json
import urllib.request

import pandas as pd

URL = ("https://query1.finance.yahoo.com/v8/finance/chart/{sym}?period1={p1}&period2={p2}"
       "&interval=1d&events=div%2Csplit")
YEARS = {"max": 60, "2y": 2, "5y": 5}


def daily_closes(symbol: str, rng: str = "max") -> pd.Series:
    # range=max makes Yahoo silently return MONTHLY bars, so ask for explicit dates.
    import time
    p2 = int(time.time())
    p1 = max(0, p2 - int(YEARS[rng] * 365.25 * 86400))
    req = urllib.request.Request(URL.format(sym=symbol, p1=p1, p2=p2), headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=30) as r:
        res = json.load(r)["chart"]["result"][0]
    ind = res["indicators"]
    closes = (ind.get("adjclose") or [{}])[0].get("adjclose") or ind["quote"][0]["close"]
    idx = pd.to_datetime(res["timestamp"], unit="s").normalize()
    s = pd.Series(closes, index=idx, name=symbol, dtype=float).dropna()
    s = s[~s.index.duplicated(keep="last")]
    gaps = s.index.to_series().diff().dt.days.median()
    if len(s) > 50 and gaps > 5:
        raise RuntimeError(f"{symbol}: got non-daily data (median gap {gaps} days)")
    return s
