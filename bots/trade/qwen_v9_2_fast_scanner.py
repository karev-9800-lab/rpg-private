"""Read-only Binance scanner for the Qwen v9.2-fast shadow engine."""
from __future__ import annotations

import argparse
import json
import time
from urllib.parse import urlencode
from urllib.request import urlopen

import pandas as pd

from qwen_v9_2_fast_shadow_engine import FastBreakoutRetestShadowEngine

SYMBOLS = ("BTCUSDT", "ETHUSDT", "SOLUSDT")


def fetch(symbol: str, interval: str, limit: int = 1000) -> pd.DataFrame:
    url = "https://api.binance.com/api/v3/klines?" + urlencode(
        {"symbol": symbol, "interval": interval, "limit": limit}
    )
    with urlopen(url, timeout=20) as response:
        rows = json.load(response)
    now = int(time.time() * 1000)
    clean = [
        [pd.to_datetime(int(row[0]), unit="ms", utc=True), *map(float, row[1:6])]
        for row in rows
        if int(row[6]) < now
    ]
    return pd.DataFrame(clean, columns=["Date", "Open", "High", "Low", "Close", "Volume"]).set_index("Date")


def scan() -> dict:
    engine = FastBreakoutRetestShadowEngine()
    results = {}
    for symbol in SYMBOLS:
        results[symbol] = engine.evaluate(
            fetch(symbol, "1d", 300), fetch(symbol, "4h", 500), fetch(symbol, "15m", 1000)
        ).to_dict()
    return {"version": "v9.2-fast-shadow", "execution_authority": False, "results": results}


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.parse_args()
    print(json.dumps(scan(), ensure_ascii=False, indent=2))
