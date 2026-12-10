"""Qwen v9.2-fast: signal-only horizontal breakout/retest engine.

Research status only. The engine accepts already closed candles and cannot place
orders. The first frozen lane is long-only because the retained historical
short subset was negative.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Any

import numpy as np
import pandas as pd


@dataclass(frozen=True)
class FastShadowSignal:
    action: str
    status: str
    setup_bar_utc: str | None
    breakout_bar_utc: str | None
    reference_entry: float | None
    stop_loss: float | None
    take_profit: float | None
    risk_reward: float
    reason: str
    execution_authority: bool = False

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


class FastBreakoutRetestShadowEngine:
    """Closed 15m breakout/retest with closed 1D and 4H trend filters."""

    LEVEL_LOOKBACK = 40
    MAX_RETEST_BARS = 8
    BODY_MIN = 0.55
    BREAKOUT_VOLUME_MIN = 1.20
    BREAKOUT_RANGE_ATR_MIN = 1.20
    RETEST_VOLUME_MIN = 0.70
    RETEST_TOLERANCE_ATR = 0.25
    STOP_BUFFER_ATR = 0.20
    MIN_RISK_ATR = 0.50
    MAX_RISK_ATR = 3.50
    TARGET_R = 3.0

    @staticmethod
    def _hold(reason: str) -> FastShadowSignal:
        return FastShadowSignal("HOLD", "not_armed", None, None, None, None, None, 3.0, reason)

    @staticmethod
    def _clean(frame: pd.DataFrame) -> pd.DataFrame:
        required = ["Open", "High", "Low", "Close", "Volume"]
        if frame is None or frame.empty or not set(required).issubset(frame.columns):
            return pd.DataFrame(columns=required)
        data = frame[required].copy().sort_index()
        for column in required:
            data[column] = pd.to_numeric(data[column], errors="coerce")
        return data.dropna()

    @staticmethod
    def _ema(series: pd.Series, span: int) -> pd.Series:
        return series.ewm(span=span, adjust=False).mean()

    @staticmethod
    def _atr(frame: pd.DataFrame) -> pd.Series:
        previous = frame.Close.shift(1)
        true_range = pd.concat(
            [frame.High - frame.Low, (frame.High - previous).abs(), (frame.Low - previous).abs()], axis=1
        ).max(axis=1)
        return true_range.ewm(alpha=1 / 14, adjust=False, min_periods=14).mean()

    @staticmethod
    def _utc(value: Any) -> str:
        timestamp = pd.Timestamp(value)
        timestamp = timestamp.tz_localize("UTC") if timestamp.tzinfo is None else timestamp.tz_convert("UTC")
        return timestamp.isoformat()

    def evaluate(
        self,
        daily: pd.DataFrame,
        four_hour: pd.DataFrame,
        fifteen_minute: pd.DataFrame,
    ) -> FastShadowSignal:
        daily = self._clean(daily)
        four_hour = self._clean(four_hour)
        fast = self._clean(fifteen_minute)
        if len(daily) < 60 or len(four_hour) < 60 or len(fast) < self.LEVEL_LOOKBACK + 20:
            return self._hold("insufficient_closed_history")

        daily20, daily50 = self._ema(daily.Close, 20), self._ema(daily.Close, 50)
        h4_20, h4_50 = self._ema(four_hour.Close, 20), self._ema(four_hour.Close, 50)
        daily_long = daily.Close.iloc[-1] > daily20.iloc[-1] > daily50.iloc[-1]
        h4_long = four_hour.Close.iloc[-1] > h4_20.iloc[-1] > h4_50.iloc[-1]
        if not daily_long or not h4_long:
            return self._hold("closed_1d_4h_long_alignment_missing")

        atr = self._atr(fast)
        ema20 = self._ema(fast.Close, 20)
        volume_mean = fast.Volume.shift(1).rolling(20).mean().replace(0, np.nan)
        volume_ratio = fast.Volume / volume_mean
        current_index = len(fast) - 1
        current = fast.iloc[current_index]
        current_atr = float(atr.iloc[current_index])
        if not np.isfinite(current_atr) or current_atr <= 0:
            return self._hold("latest_atr_unavailable")

        first = max(self.LEVEL_LOOKBACK, current_index - self.MAX_RETEST_BARS)
        for breakout_index in range(current_index - 1, first - 1, -1):
            bar = fast.iloc[breakout_index]
            prior = fast.iloc[breakout_index - self.LEVEL_LOOKBACK : breakout_index]
            if len(prior) < self.LEVEL_LOOKBACK:
                continue
            level = float(prior.High.max())
            candle_range = float(bar.High - bar.Low)
            body = abs(float(bar.Close - bar.Open)) / candle_range if candle_range > 0 else 0.0
            bar_atr = float(atr.iloc[breakout_index])
            displacement = (
                float(volume_ratio.iloc[breakout_index]) >= self.BREAKOUT_VOLUME_MIN
                or (np.isfinite(bar_atr) and candle_range >= self.BREAKOUT_RANGE_ATR_MIN * bar_atr)
            )
            breakout = float(bar.Close) > level and float(bar.Close) > float(bar.Open) and body >= self.BODY_MIN
            if not breakout or not displacement:
                continue

            tolerance = self.RETEST_TOLERANCE_ATR * current_atr
            retest = (
                float(current.Low) <= level + tolerance
                and float(current.Close) > level
                and float(current.Close) > float(current.Open)
                and float(current.Close) > float(ema20.iloc[current_index])
                and float(volume_ratio.iloc[current_index]) >= self.RETEST_VOLUME_MIN
            )
            if not retest:
                continue

            entry = float(current.Close)
            stop = min(float(bar.Low), float(current.Low)) - self.STOP_BUFFER_ATR * current_atr
            risk = entry - stop
            risk_atr = risk / current_atr
            if not self.MIN_RISK_ATR <= risk_atr <= self.MAX_RISK_ATR:
                return self._hold(f"structural_stop_outside_bounds; risk_atr={risk_atr:.2f}")
            target = entry + self.TARGET_R * risk
            return FastShadowSignal(
                "LONG",
                "shadow_armed",
                self._utc(fast.index[current_index]),
                self._utc(fast.index[breakout_index]),
                entry,
                stop,
                target,
                self.TARGET_R,
                (
                    f"closed_horizontal_breakout_retest; lag={current_index-breakout_index}; "
                    f"breakout_volume={float(volume_ratio.iloc[breakout_index]):.2f}x; "
                    f"retest_volume={float(volume_ratio.iloc[current_index]):.2f}x; risk_atr={risk_atr:.2f}"
                ),
            )
        return self._hold("no_closed_horizontal_breakout_retest")
