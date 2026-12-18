"""Trend filter: hold the risk asset while it is above its long moving average,
otherwise hold the safe asset. A small band around the average avoids flipping
back and forth when the price hugs the line (fewer trades, lower costs)."""
import pandas as pd

RISK_ON, RISK_OFF = "risk_on", "risk_off"


def signals(close: pd.Series, sma_days: int = 200, band: float = 0.01) -> pd.Series:
    """Return the regime (RISK_ON / RISK_OFF) decided at each day's close.
    Days before the average exists are RISK_OFF."""
    sma = close.rolling(sma_days).mean()
    state, out = RISK_OFF, []
    for price, avg in zip(close, sma):
        if pd.isna(avg):
            state = RISK_OFF
        elif price > avg * (1 + band):
            state = RISK_ON
        elif price < avg * (1 - band):
            state = RISK_OFF
        out.append(state)  # inside the band: keep the previous state
    return pd.Series(out, index=close.index, name="regime")


def current_regime(close: pd.Series, sma_days: int = 200, band: float = 0.01) -> str:
    if len(close) < sma_days:
        raise ValueError(f"need {sma_days} closes, got {len(close)}")
    return signals(close, sma_days, band).iloc[-1]
