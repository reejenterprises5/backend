"""One automatic run of the Bitcoin bot on Binance. Schedule it once a day just
after 00:00 UTC (when the daily candle closes), e.g. cron: 10 0 * * *
Safe by default:
  * Binance TESTNET (fake money) unless config mode == "live" AND env BINANCE_ALLOW_LIVE=yes
  * a file named STOP next to the config halts all trading
  * --dry-run prints the orders without sending them
  * only trades the one configured pair; spot only, no leverage/futures/margin
  * a single buy never spends more than max_trade_quote"""
import argparse
import datetime as dt
import json
import os
from pathlib import Path

from bot.binance import Binance, round_step
from bot.strategy import RISK_ON, current_regime

ROOT = Path(__file__).resolve().parent.parent


def plan(regime, balances, price, filt, cfg):
    """Return [] or one order: ("BUY", quote_amount) / ("SELL", qty_string)."""
    base = balances.get(cfg["base_asset"], 0.0)
    quote = balances.get(cfg["quote_asset"], 0.0)
    if regime == RISK_ON:
        spend = min(quote * cfg["invest_fraction"], cfg["max_trade_quote"])
        if spend >= max(filt["min_notional"], 10):
            return [("BUY", round(spend, 2))]
    else:
        qty = round_step(base, filt["step"])
        if float(qty) >= filt["min_qty"] and float(qty) * price >= max(filt["min_notional"], 10):
            return [("SELL", qty)]
    return []


def log(entry):
    d = ROOT / "logs"
    d.mkdir(exist_ok=True)
    with open(d / "binance_runs.jsonl", "a") as f:
        f.write(json.dumps(entry) + "\n")
    print(json.dumps(entry, indent=2))


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--dry-run", action="store_true")
    p.add_argument("--config", default=str(ROOT / "config_binance.json"))
    a = p.parse_args()
    cfg = json.loads(Path(a.config).read_text())
    entry = {"time_utc": dt.datetime.now(dt.UTC).isoformat(timespec="seconds"), "mode": cfg["mode"],
             "symbol": cfg["symbol"]}
    if (ROOT / "STOP").exists():
        entry["result"] = "halted: STOP file present"
        return log(entry)
    live = cfg["mode"] == "live" and os.environ.get("BINANCE_ALLOW_LIVE") == "yes"
    if cfg["mode"] == "live" and not live:
        entry["result"] = "refused: live mode needs BINANCE_ALLOW_LIVE=yes"
        return log(entry)

    ex = Binance(cfg["live_url"] if live else cfg["testnet_url"], cfg["market_data_url"])
    # signal from the REAL market's completed daily candles (testnet prices are not real)
    closes = ex.daily_closes(cfg["symbol"])
    regime = current_regime(closes, cfg["sma_days"], cfg["band"])
    filt = ex.filters(cfg["symbol"])
    if filt["status"] != "TRADING":
        entry["result"] = f"skipped: {cfg['symbol']} status {filt['status']}"
        return log(entry)
    price = ex.price(cfg["symbol"])
    bal = ex.balances()
    orders = plan(regime, bal, price, filt, cfg)
    entry.update(regime=regime, signal_close_date=str(closes.index[-1].date()), price=price,
                 balances={k: bal.get(k, 0.0) for k in (cfg["base_asset"], cfg["quote_asset"])},
                 orders=[{"side": s, "amount": v} for s, v in orders])
    if a.dry_run:
        entry["result"] = "dry run: nothing sent"
        return log(entry)
    sent = []
    for side, v in orders:
        o = ex.market_buy(cfg["symbol"], v) if side == "BUY" else ex.market_sell(cfg["symbol"], v)
        sent.append({"orderId": o.get("orderId"), "side": side, "status": o.get("status"),
                     "executedQty": o.get("executedQty"), "quoteQty": o.get("cummulativeQuoteQty")})
    entry["result"] = "sent" if sent else "no change needed"
    entry["sent"] = sent
    log(entry)


if __name__ == "__main__":
    main()
