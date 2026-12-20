"""Minimal Alpaca trading API client (account, positions, market orders)."""
import json
import os
import urllib.request


class Alpaca:
    def __init__(self, base_url: str):
        self.base = base_url.rstrip("/")
        # In this cloud environment the proxy injects real keys; locally set them as env vars.
        self.headers = {"APCA-API-KEY-ID": os.environ.get("ALPACA_KEY_ID", "injected"),
                        "APCA-API-SECRET-KEY": os.environ.get("ALPACA_SECRET_KEY", "injected"),
                        "Content-Type": "application/json"}

    def _call(self, method, path, body=None):
        data = json.dumps(body).encode() if body is not None else None
        req = urllib.request.Request(self.base + path, data=data, method=method, headers=self.headers)
        with urllib.request.urlopen(req, timeout=30) as r:
            txt = r.read()
            return json.loads(txt) if txt else None

    def account(self):
        return self._call("GET", "/v2/account")

    def clock(self):
        return self._call("GET", "/v2/clock")

    def positions(self) -> dict:
        return {p["symbol"]: p for p in self._call("GET", "/v2/positions")}

    def market_order(self, symbol, side, notional=None, qty=None):
        body = {"symbol": symbol, "side": side, "type": "market", "time_in_force": "day"}
        if qty is not None:
            body["qty"] = str(qty)
        else:
            body["notional"] = f"{notional:.2f}"
        return self._call("POST", "/v2/orders", body)
