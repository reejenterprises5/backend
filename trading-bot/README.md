# Trading bot (separate from the YouTube pipeline)

**Strategy: trend filter on the S&P 500.** Once a day the bot compares SPY's
close with its 200-day average. Above it (by more than 1%) -> hold SPY.
Below it (by more than 1%) -> move everything into BIL (US T-bills, ~cash).
In between -> do nothing. That gives a handful of trades a year.

Why this one: it is simple, cheap to run (few trades, low fees), well studied,
and its main documented benefit is **cutting big crashes** (2000-02, 2008,
2020, 2022). Honest downsides: in choppy markets it gets whipsawed, and in
strong bull markets it usually earns a bit *less* than just holding SPY. No
strategy is guaranteed to make money.

## Stages
1. **Test dummy (done, works offline)** - `python3 -m bot.dummy` runs the real
   bot logic against a fake broker with $10k play money on generated markets
   (bull, crash, sideways). `--real` replays real SPY/BIL history.
2. **Backtest on real data** - `python3 -m bot.backtest` (needs Yahoo Finance).
3. **Final bot, paper money** - `python3 -m bot.run` once per trading day on an
   Alpaca *paper* account (free, simulated money, real market prices).
   `--dry-run` shows the orders without sending them.
4. **Live money** - only if the owner decides: set `"mode": "live"` in
   `config.json` **and** env `TRADING_BOT_ALLOW_LIVE=yes`. Both are required.

## Safety
- Paper by default; live needs two separate switches.
- Create a file named `STOP` in this folder to halt all trading instantly.
- Only ever trades SPY and BIL; no leverage, no shorting, keeps 2% in cash.
- Skips when the market is closed or the account is blocked.
- Every run is logged to `logs/runs.jsonl`.

## Tests
`python3 -m pytest -q tests`
