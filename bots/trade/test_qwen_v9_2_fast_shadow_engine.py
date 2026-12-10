import unittest

import numpy as np
import pandas as pd

from qwen_v9_2_fast_shadow_engine import FastBreakoutRetestShadowEngine


def frame(periods, freq, start=100.0, step=0.08, volume=100.0):
    index = pd.date_range("2026-01-01", periods=periods, freq=freq, tz="UTC")
    close = start + np.arange(periods) * step
    return pd.DataFrame(
        {"Open": close - 0.05, "High": close + 0.20, "Low": close - 0.20, "Close": close, "Volume": volume},
        index=index,
    )


class FastEngineTests(unittest.TestCase):
    def test_insufficient_history_holds(self):
        tiny = frame(10, "15min")
        result = FastBreakoutRetestShadowEngine().evaluate(tiny, tiny, tiny)
        self.assertEqual(result.action, "HOLD")
        self.assertFalse(result.execution_authority)

    def test_closed_breakout_and_retest_arms_long(self):
        daily = frame(100, "1D", step=0.30)
        four_hour = frame(100, "4h", step=0.15)
        fast = frame(100, "15min", step=0.01)
        breakout_index = 98
        prior_high = float(fast.High.iloc[breakout_index - 40 : breakout_index].max())
        fast.iloc[breakout_index, fast.columns.get_loc("Open")] = prior_high - 0.05
        fast.iloc[breakout_index, fast.columns.get_loc("Low")] = prior_high - 0.10
        fast.iloc[breakout_index, fast.columns.get_loc("High")] = prior_high + 0.90
        fast.iloc[breakout_index, fast.columns.get_loc("Close")] = prior_high + 0.80
        fast.iloc[breakout_index, fast.columns.get_loc("Volume")] = 180.0
        fast.iloc[99, fast.columns.get_loc("Open")] = prior_high + 0.08
        fast.iloc[99, fast.columns.get_loc("Low")] = prior_high + 0.01
        fast.iloc[99, fast.columns.get_loc("High")] = prior_high + 0.32
        fast.iloc[99, fast.columns.get_loc("Close")] = prior_high + 0.28
        fast.iloc[99, fast.columns.get_loc("Volume")] = 100.0
        result = FastBreakoutRetestShadowEngine().evaluate(daily, four_hour, fast)
        self.assertEqual(result.action, "LONG")
        self.assertEqual(result.risk_reward, 3.0)
        self.assertFalse(result.execution_authority)

    def test_countertrend_context_holds(self):
        daily = frame(100, "1D", start=200, step=-0.30)
        four_hour = frame(100, "4h", step=0.15)
        fast = frame(100, "15min", step=0.01)
        result = FastBreakoutRetestShadowEngine().evaluate(daily, four_hour, fast)
        self.assertEqual(result.action, "HOLD")
        self.assertIn("alignment", result.reason)


if __name__ == "__main__":
    unittest.main()
