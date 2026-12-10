# Qwen signal bot — two-version source bundle

Both versions are signal-only research software. They contain no exchange API keys and no order-placement methods.

## Long version: v9.1

- Engine: `qwen_v9_daily_shadow_engine.py`
- Scanner/service: `qwen_bot_v9_standalone_service.py`
- Test: `test_qwen_v9_daily_shadow_engine.py`, `test_qwen_v9_signal_service.py`
- Historical decision: `QWEN_V9_DECISION_2026-09-13.md`
- Rule: closed native-daily 40-bar breakout, EMA50/200, volume and candle-quality confirmation, 1.25 ATR stop, 2R target, ten-day horizon.

Run one read-only scan from the extracted folder:

`python qwen_bot_v9_standalone_service.py --once --no-notify`

## Fast version: v9.2-fast

- Engine: `qwen_v9_2_fast_shadow_engine.py`
- Scanner: `qwen_v9_2_fast_scanner.py`
- Test: `test_qwen_v9_2_fast_shadow_engine.py`
- Research specification: `QWEN_V9_2_FAST_RESEARCH_SPEC_2026-09-13.md`
- Rule: closed 15-minute horizontal breakout and retest, closed 1D/4H long alignment, displacement, structural stop, 3R target.

Run one read-only scan from the extracted folder:

`python qwen_v9_2_fast_scanner.py`

## Requirements

- Python 3.11+
- `numpy`
- `pandas`
- Internet access for public Binance/Yahoo market data

The fast version is a shadow candidate with only a small retained historical subgroup. It must not be represented as proven, profitable, or authorized for real trading.
