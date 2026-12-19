"""Fake broker for the test dummy: same methods as bot.broker.Alpaca, but fills
every market order instantly at the given price with play money."""


class SimBroker:
    def __init__(self, cash=10_000.0, fee=0.0005):
        self.cash, self.fee, self.qty, self.prices, self.trades = cash, fee, {}, {}, []

    def set_prices(self, prices: dict):
        self.prices.update(prices)

    def clock(self):
        return {"is_open": True}

    def account(self):
        eq = self.cash + sum(q * self.prices[s] for s, q in self.qty.items())
        return {"equity": str(eq), "buying_power": str(self.cash)}

    def positions(self):
        return {s: {"symbol": s, "qty": str(q), "market_value": str(q * self.prices[s])}
                for s, q in self.qty.items() if q > 0}

    def market_order(self, symbol, side, notional=None, qty=None):
        px = self.prices[symbol]
        q = float(qty) if qty is not None else float(notional) / px
        if side == "buy":
            q = min(q, self.cash / (px * (1 + self.fee)))
            self.cash -= q * px * (1 + self.fee)
            self.qty[symbol] = self.qty.get(symbol, 0) + q
        else:
            q = min(q, self.qty.get(symbol, 0))
            self.cash += q * px * (1 - self.fee)
            self.qty[symbol] -= q
        self.trades.append({"symbol": symbol, "side": side, "qty": round(q, 4), "price": round(px, 2)})
        return {"id": f"sim-{len(self.trades)}", "status": "filled"}
