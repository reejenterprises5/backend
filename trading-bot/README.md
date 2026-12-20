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

## Running it automatically (GitHub Actions)
`.github/workflows/trading-bot.yml` runs the bot every weekday at 15:07 UTC
(10:07 or 11:07 New York time) on **paper money only**: the workflow refuses live mode.
1. Alpaca: sign up, switch to the *Paper* account, generate API keys.
2. GitHub repo > Settings > Secrets and variables > Actions > add
   `ALPACA_KEY_ID` and `ALPACA_SECRET_KEY`. Never paste keys into chat or commit them.
3. Merge this branch into the default branch (schedules only run from there).
4. Actions tab > trading-bot > "Run workflow" with *dry run* ticked to test.
To pause: disable the workflow in the Actions tab, or commit a `STOP` file.
Note: this repo is public, so run logs (account value, orders) are visible to anyone.
Make the repo private before ever using real money.

# Binance version (Bitcoin)
Same strategy on Bitcoin: hold BTC while its daily close is >3% above the
200-day average, hold the stablecoin (USDT, or USDC) when >3% below.
Backtest since 2018 incl. fees: ~31%/yr vs ~24%/yr holding BTC; worst drop -51% vs -77%.
Crypto is far more volatile than stocks: expect big swings even with the filter.

- Test dummy: `python3 -m bot.dummy --config config_binance.json` (add `--real` for real BTC history)
- Backtest:   `python3 -m bot.backtest --config config_binance.json`
- Bot run:    `python3 -m bot.binance_run` (`--dry-run` to only show orders)

**Must run outside the USA.** Binance.com (and its testnet) refuse US connections
(HTTP 451), which includes GitHub's free Actions servers. Run it on your own
computer or a small server outside the US. Running it several times a day is
harmless: it only trades when the signal changes.

## Setup
1. Testnet (fake money) keys: log in at https://testnet.binance.vision with GitHub,
   "Generate HMAC_SHA256 Key". You get a test balance automatically.
2. On the computer that will run it (Python 3.10+):
   ```
   git clone https://github.com/reejenterprises5/backend && cd backend/trading-bot
   pip install pandas numpy
   export BINANCE_API_KEY=...  BINANCE_API_SECRET=...   # Windows: set VAR=...
   python3 -m bot.binance_run --dry-run
   ```
   **Windows (easiest):** download the repo, open PowerShell in `trading-bot`, run
   `powershell -ExecutionPolicy Bypass -File windows\install.ps1` - it does steps 2-3 for you.
3. Schedule it daily after 00:00 UTC (05:00 Pakistan time): cron `10 0 * * *` (Linux/Mac) or Task Scheduler (Windows).
4. In the EU/EEA, USDT is restricted: set `"quote_asset": "USDC"`, `"symbol": "BTCUSDC"` in config_binance.json.

## Real money (only after weeks on testnet, and only your decision)
- Create the key on binance.com with **"Enable Spot Trading" only - never enable withdrawals** -
  and restrict it to your computer's IP address.
- Set `"mode": "live"` in config_binance.json AND env `BINANCE_ALLOW_LIVE=yes`.
- `max_trade_quote` (default 1000) caps how much one buy can spend. Start small.
