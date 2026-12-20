from bot.binance import round_step, sign
from bot.binance_run import plan
from bot.strategy import RISK_OFF, RISK_ON

CFG = {"base_asset": "BTC", "quote_asset": "USDT", "invest_fraction": 0.98, "max_trade_quote": 1000}
FILT = {"step": "0.00001000", "min_qty": 0.00001, "min_notional": 5.0}


def test_signature_matches_binance_docs_example():
    secret = "NhqPtmdSJYdKjVHjA7PZj4Mge3R5YNiP1e3UZjInClVN65XAbvqqM6A7H5fATj0j"
    q = ("symbol=LTCBTC&side=BUY&type=LIMIT&timeInForce=GTC&quantity=1&price=0.1"
         "&recvWindow=5000&timestamp=1499827319559")
    assert sign(q, secret) == "c8db56825ae71d6d79447849e617115f4a920fa2acdcab2b053c4b2838bd6b71"


def test_round_step_rounds_down():
    assert round_step(0.123456789, "0.00001000") == "0.12345"
    assert round_step(5.9, "1.00000000") == "5"


def test_risk_on_buys_capped_amount():
    assert plan(RISK_ON, {"USDT": 500.0}, 90_000, FILT, CFG) == [("BUY", 490.0)]
    assert plan(RISK_ON, {"USDT": 50_000.0}, 90_000, FILT, CFG) == [("BUY", 1000)]


def test_risk_off_sells_all_btc_rounded():
    assert plan(RISK_OFF, {"BTC": 0.0123456}, 90_000, FILT, CFG) == [("SELL", "0.01234")]


def test_dust_and_already_positioned_do_nothing():
    assert plan(RISK_OFF, {"BTC": 0.00001, "USDT": 100}, 90_000, FILT, CFG) == []
    assert plan(RISK_ON, {"USDT": 3.0, "BTC": 0.5}, 90_000, FILT, CFG) == []
