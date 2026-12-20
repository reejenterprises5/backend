"""TEST DUMMY: runs the real bot logic (strategy + order planning) day by day
against a fake broker with play money. Works offline with generated prices, or
with real history (--real) once Yahoo Finance is reachable.

  python3 -m bot.dummy                 # 3 synthetic market scenarios
  python3 -m bot.dummy --real          # replay real SPY/BIL history"""
import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd

from bot.backtest import stats
from bot.run import plan_orders
from bot.simbroker import SimBroker
from bot.strategy import current_regime, signals

ROOT = Path(__file__).resolve().parent.parent


def synthetic(kind, days=1500, seed=7):
    """Generated markets: steady bull, a 2008-style crash, and a sideways chop."""
    rng = np.random.default_rng(seed)
    noise = rng.normal(0, 0.011, days)
    drift = {"bull": np.full(days, 0.0005),
             "crash": np.r_[np.full(500, 0.0005), np.full(250, -0.003), np.full(days - 750, 0.0007)],
             "chop": np.zeros(days)}[kind]
    if kind == "crash":
        noise[500:750] *= 2.2
    idx = pd.bdate_range("2015-01-01", periods=days)
    risk = pd.Series(100 * np.cumprod(1 + drift + noise), index=idx)
    safe = pd.Series(100 * np.cumprod(np.full(days, 1 + 0.03 / 252)), index=idx)
    return risk, safe


def simulate(risk, safe, cfg, cash=10_000.0):
    sym_r, sym_s = cfg["risk_asset"], cfg["safe_asset"]
    regimes = signals(risk, cfg["sma_days"], cfg["band"])
    b, pending, curve = SimBroker(cash, cfg["cost_per_switch"]), None, []
    for i, day in enumerate(risk.index):
        b.set_prices({sym_r: risk.iloc[i], sym_s: safe.iloc[i]})
        if pending is not None:  # trade at today's close on yesterday's signal (like the live bot)
            acct = b.account()
            for s, side, kw in plan_orders(pending, float(acct["equity"]), b.positions(), cfg):
                kw.pop("_after_sell", None)
                b.market_order(s, side, **kw)
        if i >= cfg["sma_days"] - 1:
            pending = regimes.iloc[i]
        curve.append(float(b.account()["equity"]))
    eq = pd.Series(curve, index=risk.index).iloc[cfg["sma_days"]:]
    hold = risk.iloc[cfg["sma_days"]:]
    return {"start_cash": cash, "end_equity": round(eq.iloc[-1], 2), "trades": len(b.trades),
            "bot": stats(eq), "buy_and_hold": stats(hold),
            "final_positions": {s: round(q, 3) for s, q in b.qty.items() if q > 0},
            "last_trades": b.trades[-4:]}


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--real", action="store_true", help="replay real history (needs Yahoo Finance access)")
    p.add_argument("--config", default=str(ROOT / "config.json"), help="config.json or config_binance.json")
    a = p.parse_args()
    cfg = json.loads(Path(a.config).read_text())
    if "base_asset" in cfg:  # Binance config: trade BTC vs the stablecoin
        cfg = {**cfg, "risk_asset": cfg["base_asset"], "safe_asset": cfg["quote_asset"],
               "max_invested_fraction": cfg["invest_fraction"], "min_trade_value": 10}
    if a.real:
        from bot.data import daily_closes
        risk = daily_closes(cfg.get("data_symbol", cfg["risk_asset"]))
        if cfg.get("data_symbol"):  # stablecoin: flat at $1
            safe = risk * 0 + 1.0
        else:
            safe = daily_closes(cfg["safe_asset"]).reindex(risk.index).ffill().fillna(1.0)
        report = {"real_history": simulate(risk, safe, cfg)}
    else:
        report = {k: simulate(*synthetic(k), cfg) for k in ("bull", "crash", "chop")}
    print(json.dumps(report, indent=2))
    (ROOT / "results").mkdir(exist_ok=True)
    tag = "" if Path(a.config).name == "config.json" else "_" + Path(a.config).stem.replace("config_", "")
    (ROOT / "results" / (f"dummy_real{tag}.json" if a.real else f"dummy_synthetic{tag}.json")).write_text(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
