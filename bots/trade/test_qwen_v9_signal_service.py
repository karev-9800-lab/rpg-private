import sys
from pathlib import Path
import unittest

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"outputs"))

import qwen_bot_v9_standalone_service as service


class SignalServiceTests(unittest.TestCase):
    def test_has_no_exchange_execution_surface(self):
        source=Path(service.__file__).read_text(encoding="utf-8").lower()
        for forbidden in ("place_order", "api/v5/trade/order", "okx", "set_leverage"):
            self.assertNotIn(forbidden,source)

    def test_stablecoins_are_excluded(self):
        self.assertTrue({"usdt","usdc"}.isdisjoint(service.ASSETS))


if __name__=="__main__": unittest.main()
