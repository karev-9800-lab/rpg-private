import unittest
from pathlib import Path
import sys

ROOT=Path(__file__).resolve().parents[1]

import numpy as np
import pandas as pd

from qwen_v9_daily_shadow_engine import DailyBreakoutShadowEngine


def frame(last_close=150.0,last_volume=2400.0):
    n=240; idx=pd.date_range("2025-01-01",periods=n,freq="D",tz="UTC")
    close=np.linspace(100,140,n); high=close+1; low=close-1; open_=close-.25; volume=np.full(n,1000.)
    # Keep the preceding 40-bar high below the final close and make the final body strong.
    close[-1]=last_close; open_[-1]=139.; high[-1]=151.; low[-1]=138.; volume[-1]=last_volume
    return pd.DataFrame({"Open":open_,"High":high,"Low":low,"Close":close,"Volume":volume},index=idx)


class DailyShadowTests(unittest.TestCase):
    def test_closed_breakout_arms_long(self):
        out=DailyBreakoutShadowEngine().evaluate(frame())
        self.assertEqual(out.action,"LONG")
        self.assertEqual(out.status,"armed_for_next_daily_open")
        self.assertFalse(out.execution_authority)
        self.assertAlmostEqual((out.take_profit-out.reference_entry)/(out.reference_entry-out.stop_loss),2.0)
        self.assertIsInstance(out.patterns,tuple)

    def test_weak_volume_is_rejected(self):
        out=DailyBreakoutShadowEngine().evaluate(frame(last_volume=1050.0))
        self.assertEqual(out.action,"HOLD")

    def test_short_history_is_rejected(self):
        out=DailyBreakoutShadowEngine().evaluate(frame().tail(100))
        self.assertEqual(out.reason,"insufficient_native_daily_history")


if __name__=="__main__":
    unittest.main()
