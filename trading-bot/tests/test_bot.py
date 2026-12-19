import numpy as np
import pandas as pd

from bot import backtest
from bot.run import plan_orders
from bot.strategy import RISK_OFF, RISK_ON, signals

CFG = {"risk_asset": "SPY", "safe_asset": "BIL", "max_invested_fraction": 0.98, "min_trade_value": 50}


def series(values):
    return pd.Series(values, index=pd.bdate_range("2020-01-01", periods=len(values)), dtype=float)


def test_uptrend_is_risk_on_and_crash_turns_risk_off():
    s = series(list(np.linspace(100, 200, 300)) + list(np.linspace(200, 120, 60)))
    sig = signals(s, 200, 0.01)
    assert sig.iloc[250] == RISK_ON
    assert sig.iloc[-1] == RISK_OFF
    assert (sig.iloc[:199] == RISK_OFF).all()


def test_band_prevents_flip_flopping():
    s = series([100.0] * 200 + [100.5, 99.5] * 20)  # wiggles inside the 1% band
    assert signals(s, 200, 0.01).iloc[200:].nunique() == 1


def test_backtest_has_no_lookahead():
    # a single huge jump on the day the signal first turns on must NOT be captured
    vals = [100.0] * 210 + [150.0] + [150.0] * 20
    res = backtest.run(series(vals), None, 200, 0.01, 0.0)
    assert res["strategy"].iloc[-1] == 1.0
    assert res["buy_hold"].iloc[-1] > 1.4


def test_costs_reduce_returns():
    rng = np.random.default_rng(1)
    s = series(100 * np.cumprod(1 + rng.normal(0.0003, 0.012, 1500)))
    free = backtest.run(s, None, 200, 0.01, 0.0)["strategy"].iloc[-1]
    paid = backtest.run(s, None, 200, 0.01, 0.01)["strategy"].iloc[-1]
    assert paid < free


def test_plan_switch_from_safe_to_risk():
    pos = {"BIL": {"qty": "100", "market_value": "9000"}}
    orders = plan_orders(RISK_ON, 10_000, pos, CFG)
    assert orders[0][:2] == ("BIL", "sell")
    assert orders[1][:2] == ("SPY", "buy") and abs(orders[1][2]["notional"] - 9800) < 1e-6


def test_plan_nothing_when_already_positioned():
    pos = {"SPY": {"qty": "10", "market_value": "9790"}}
    assert plan_orders(RISK_ON, 10_000, pos, CFG) == []


def test_plan_never_trades_other_symbols():
    pos = {"AAPL": {"qty": "5", "market_value": "1000"}}
    syms = {o[0] for o in plan_orders(RISK_OFF, 10_000, pos, CFG)}
    assert syms <= {"SPY", "BIL"}


def test_dummy_end_to_end_never_overspends():
    import json
    from pathlib import Path
    from bot.dummy import simulate, synthetic
    cfg = json.loads((Path(__file__).parent.parent / "config.json").read_text())
    for kind in ("bull", "crash", "chop"):
        r = simulate(*synthetic(kind), cfg)
        assert r["end_equity"] > 0 and r["trades"] >= 1
        assert len(r["final_positions"]) <= 1  # never holds both, never leverages


def test_todays_unfinished_bar_is_dropped():
    import datetime as dt
    from bot.run import completed_closes
    s = series([1.0, 2.0, 3.0])
    last = s.index[-1]
    assert len(completed_closes(s, dt.datetime(last.year, last.month, last.day, 10, 7))) == 2
    assert len(completed_closes(s, dt.datetime(last.year, last.month, last.day, 17, 0))) == 3
    assert len(completed_closes(s, last + dt.timedelta(days=1, hours=10))) == 3
