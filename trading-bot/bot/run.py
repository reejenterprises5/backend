"""One fully automatic run: read prices, decide the regime, rebalance the account.
Schedule it once per trading day (see README). Safe by default:
  * paper trading unless config mode == "live" AND env TRADING_BOT_ALLOW_LIVE=yes
  * a file named STOP next to config.json halts all trading
  * --dry-run prints the orders without sending them
  * no leverage, no shorting; only the two configured symbols are ever traded"""
import argparse
import datetime as dt
import json
import os
from pathlib import Path

from bot.data import daily_closes
from bot.strategy import RISK_ON, current_regime

ROOT = Path(__file__).resolve().parent.parent


def plan_orders(regime, equity, positions, cfg):
    """Return a list of (symbol, side, kwargs) to move the account to the target."""
    hold, other = ((cfg["risk_asset"], cfg["safe_asset"]) if regime == RISK_ON
                   else (cfg["safe_asset"], cfg["risk_asset"]))
    orders = []
    if other in positions and float(positions[other]["qty"]) > 0:
        orders.append((other, "sell", {"qty": positions[other]["qty"]}))
    target = equity * cfg["max_invested_fraction"]
    held = float(positions[hold]["market_value"]) if hold in positions else 0.0
    # cash freed by the sell above counts toward the buy
    freed = float(positions[other]["market_value"]) if other in positions else 0.0
    gap = target - held
    if gap > cfg["min_trade_value"]:
        orders.append((hold, "buy", {"notional": gap, "_after_sell": freed > 0}))
    return orders


def completed_closes(close, now=None):
    """Drop today's still-forming bar so signals use finished daily closes only,
    matching the backtest (decide on a close, trade the next day)."""
    import zoneinfo
    now = now or dt.datetime.now(zoneinfo.ZoneInfo("America/New_York"))
    if len(close) and close.index[-1].date() >= now.date() and now.hour < 16:
        return close.iloc[:-1]
    return close


def log(entry):
    d = ROOT / "logs"
    d.mkdir(exist_ok=True)
    with open(d / "runs.jsonl", "a") as f:
        f.write(json.dumps(entry) + "\n")
    print(json.dumps(entry, indent=2))


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--dry-run", action="store_true")
    a = p.parse_args()
    cfg = json.loads((ROOT / "config.json").read_text())
    entry = {"time_utc": dt.datetime.now(dt.UTC).isoformat(timespec="seconds"), "mode": cfg["mode"]}

    if (ROOT / "STOP").exists():
        entry["result"] = "halted: STOP file present"
        return log(entry)

    live = cfg["mode"] == "live" and os.environ.get("TRADING_BOT_ALLOW_LIVE") == "yes"
    if cfg["mode"] == "live" and not live:
        entry["result"] = "refused: live mode needs TRADING_BOT_ALLOW_LIVE=yes"
        return log(entry)

    from bot.broker import Alpaca
    broker = Alpaca(cfg["alpaca_live_url"] if live else cfg["alpaca_paper_url"])
    if not broker.clock()["is_open"] and not a.dry_run:
        entry["result"] = "skipped: market closed"
        return log(entry)

    closes = completed_closes(daily_closes(cfg["risk_asset"], "2y"))
    regime = current_regime(closes, cfg["sma_days"], cfg["band"])
    entry["signal_close_date"] = str(closes.index[-1].date())
    acct = broker.account()
    if acct.get("trading_blocked") or acct.get("account_blocked"):
        entry["result"] = "refused: account blocked"
        return log(entry)
    equity = float(acct["equity"])
    orders = plan_orders(regime, equity, broker.positions(), cfg)
    entry.update(regime=regime, equity=equity,
                 orders=[{"symbol": s, "side": sd, **{k: v for k, v in kw.items() if not k.startswith("_")}}
                         for s, sd, kw in orders])

    if a.dry_run:
        entry["result"] = "dry run: nothing sent"
        return log(entry)

    import time
    sent = []
    for sym, side, kw in orders:
        if kw.pop("_after_sell", False):
            time.sleep(5)  # let the sell fill so its cash is available
            kw["notional"] = min(kw["notional"], float(broker.account()["buying_power"]) * 0.99)
        o = broker.market_order(sym, side, **kw)
        sent.append({"id": o["id"], "symbol": sym, "side": side, "status": o["status"]})
    entry["result"] = "sent" if sent else "no change needed"
    entry["sent"] = sent
    log(entry)


if __name__ == "__main__":
    main()
