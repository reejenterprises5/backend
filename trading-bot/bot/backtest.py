"""Backtest the trend filter against simply holding the risk asset.

Conservative timing: the regime is decided at day t's close and the trade is
filled at day t+1's close, so it first earns day t+2's return. Every switch
pays `cost_per_switch` (slippage + spread)."""
import argparse
import json
import math
from pathlib import Path

import pandas as pd

from bot.strategy import RISK_ON, signals

ROOT = Path(__file__).resolve().parent.parent


def run(risk: pd.Series, safe: pd.Series | None, sma_days=200, band=0.01, cost=0.0005) -> pd.DataFrame:
    df = pd.DataFrame({"risk": risk})
    df["safe"] = safe.reindex(df.index) if safe is not None else float("nan")
    r_risk = df["risk"].pct_change().fillna(0)
    r_safe = df["safe"].pct_change().fillna(0)  # before the safe ETF existed: cash at 0%
    regime = signals(df["risk"], sma_days, band)
    w = (regime == RISK_ON).astype(float).shift(2).fillna(0)
    switches = w.diff().abs().fillna(0)
    strat = w * r_risk + (1 - w) * r_safe - switches * cost
    out = pd.DataFrame({"strategy": (1 + strat).cumprod(), "buy_hold": (1 + r_risk).cumprod(),
                        "weight": w, "regime": regime})
    out.attrs["switches"] = int(switches.sum())
    return out.iloc[sma_days:]


def stats(equity: pd.Series) -> dict:
    equity = equity / equity.iloc[0]
    years = (equity.index[-1] - equity.index[0]).days / 365.25
    daily = equity.pct_change().dropna()
    dd = equity / equity.cummax() - 1
    sd = daily.std()
    return {"cagr_pct": round((equity.iloc[-1] ** (1 / years) - 1) * 100, 2),
            "max_drawdown_pct": round(dd.min() * 100, 1),
            "sharpe": round(daily.mean() / sd * math.sqrt(252), 2) if sd else 0.0,
            "growth_of_10k": round(10_000 * equity.iloc[-1])}


def report(res: pd.DataFrame) -> dict:
    return {"from": str(res.index[0].date()), "to": str(res.index[-1].date()),
            "trades": res.attrs.get("switches"),
            "time_invested_pct": round(res["weight"].mean() * 100, 1),
            "strategy": stats(res["strategy"]), "buy_and_hold": stats(res["buy_hold"])}


def main():
    from bot.data import daily_closes
    cfg = json.loads((ROOT / "config.json").read_text())
    p = argparse.ArgumentParser()
    p.add_argument("--start", default=None, help="e.g. 2000-01-01")
    a = p.parse_args()
    risk, safe = daily_closes(cfg["risk_asset"]), daily_closes(cfg["safe_asset"])
    if a.start:
        risk = risk[a.start:]
    res = run(risk, safe, cfg["sma_days"], cfg["band"], cfg["cost_per_switch"])
    rep = report(res)
    print(json.dumps(rep, indent=2))
    out = ROOT / "results"
    out.mkdir(exist_ok=True)
    (out / "backtest.json").write_text(json.dumps(rep, indent=2))
    res[["strategy", "buy_hold"]].to_csv(out / "equity.csv")


if __name__ == "__main__":
    main()
