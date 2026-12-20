"""Minimal Binance Spot client: signed account/order calls (HMAC-SHA256) and
public market data. Keys come from env BINANCE_API_KEY / BINANCE_API_SECRET."""
import hashlib
import hmac
import json
import os
import time
import urllib.parse
import urllib.request
from decimal import ROUND_DOWN, Decimal


def sign(query: str, secret: str) -> str:
    return hmac.new(secret.encode(), query.encode(), hashlib.sha256).hexdigest()


def round_step(qty: float, step: str) -> str:
    """Round DOWN to the exchange's LOT_SIZE step (e.g. '0.00001000')."""
    s = Decimal(step).normalize()
    return str((Decimal(str(qty)) / s).to_integral_value(ROUND_DOWN) * s)


class Binance:
    def __init__(self, base_url: str, data_url: str | None = None):
        self.base = base_url.rstrip("/")
        self.data = (data_url or base_url).rstrip("/")
        self.key = os.environ.get("BINANCE_API_KEY", "")
        self.secret = os.environ.get("BINANCE_API_SECRET", "")

    def _get(self, url):
        req = urllib.request.Request(url, headers={"User-Agent": "trading-bot"})
        with urllib.request.urlopen(req, timeout=30) as r:
            return json.load(r)

    def _signed(self, method, path, params):
        if not (self.key and self.secret):
            raise RuntimeError("set BINANCE_API_KEY and BINANCE_API_SECRET")
        params = {**params, "recvWindow": 5000, "timestamp": int(time.time() * 1000)}
        q = urllib.parse.urlencode(params)
        q += "&signature=" + sign(q, self.secret)
        url = f"{self.base}{path}?{q}" if method == "GET" else f"{self.base}{path}"
        data = None if method == "GET" else q.encode()
        req = urllib.request.Request(url, data=data, method=method, headers={
            "X-MBX-APIKEY": self.key, "Content-Type": "application/x-www-form-urlencoded"})
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            raise RuntimeError(f"Binance {e.code}: {e.read().decode()[:300]}") from None

    # public
    def ping(self):
        return self._get(self.base + "/api/v3/ping")

    def price(self, symbol):
        return float(self._get(f"{self.base}/api/v3/ticker/price?symbol={symbol}")["price"])

    def filters(self, symbol) -> dict:
        info = self._get(f"{self.base}/api/v3/exchangeInfo?symbol={symbol}")["symbols"][0]
        f = {x["filterType"]: x for x in info["filters"]}
        notional = f.get("NOTIONAL", f.get("MIN_NOTIONAL", {})).get("minNotional", "5")
        return {"step": f["LOT_SIZE"]["stepSize"], "min_qty": float(f["LOT_SIZE"]["minQty"]),
                "min_notional": float(notional), "status": info["status"]}

    def daily_closes(self, symbol, limit=400):
        """Completed daily candles only (the still-open candle is dropped)."""
        import pandas as pd
        rows = self._get(f"{self.data}/api/v3/klines?symbol={symbol}&interval=1d&limit={limit}")
        now = int(time.time() * 1000)
        rows = [r for r in rows if r[6] < now]  # r[6] = candle close time
        idx = pd.to_datetime([r[0] for r in rows], unit="ms")
        return pd.Series([float(r[4]) for r in rows], index=idx, name=symbol)

    # signed
    def balances(self) -> dict:
        acct = self._signed("GET", "/api/v3/account", {"omitZeroBalances": "true"})
        if not acct.get("canTrade", True):
            raise RuntimeError("account cannot trade")
        return {b["asset"]: float(b["free"]) for b in acct["balances"]}

    def market_buy(self, symbol, quote_amount: float):
        return self._signed("POST", "/api/v3/order", {"symbol": symbol, "side": "BUY", "type": "MARKET",
                                                      "quoteOrderQty": f"{quote_amount:.2f}"})

    def market_sell(self, symbol, qty: str):
        return self._signed("POST", "/api/v3/order", {"symbol": symbol, "side": "SELL", "type": "MARKET",
                                                      "quantity": qty})
