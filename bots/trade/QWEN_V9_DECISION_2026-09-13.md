# Qwen v9.1 decision — 2026-09-13

## Outcome

The highest initial win-rate candidate was rejected after external verification. Its older independent window produced 168 trades, 49.4% wins, -0.0136R mean and PF 0.971.

The retained research setup is a native-daily trend breakout:

- activation only after a closed daily candle breaks the prior 40-day range;
- close aligned with EMA50/EMA200;
- volume ratio from 1.2x to below 2.5x;
- close location at least 55% through the candle in the breakout direction;
- next daily open entry, 1.25 ATR stop, 2R target, maximum 10 daily bars;
- pessimistic stop-first ordering and 0.08% round-trip cost in replay.

## Chronological evidence

| Window | Trades | Win rate | Mean R | PF | Max DD R |
|---|---:|---:|---:|---:|---:|
| Development | 201 | 51.7% | +0.392 | 1.829 | 7.66 |
| Validation | 87 | 44.8% | +0.140 | 1.266 | 13.04 |
| Final test | 88 | 46.6% | +0.166 | 1.337 | 12.06 |

The higher-win-rate diagnostic exit (0.75R target) reached 57.6% on the final window but only +0.020R mean and PF 1.053. It is too fragile after costs and was not selected.

Compounding the final 88-trade sequence from 150 units produced 161.05 at 0.5% risk, 172.29 at 1% risk, and 195.08 at 2% risk. The 2% path had 14.3% maximum drawdown. This does not support a 150-to-1000 claim.

## Parameter decision

Entry votes retained: range structure, long-term trend, displacement volume and candle close quality.

Entry votes removed from this lane: RSI, Stochastic, news sentiment, discretionary triangle naming, squeeze percentile, EMA20 slope and multi-pattern confidence stacking. These can remain descriptive context but cannot create or strengthen a v9.1 entry.

## Integration state

`qwen_bot_v9_shadow.py` wraps the v7.3 bot without changing its notification decisions. The v9.1 daily result is attached to memory and logs only. It has no execution authority and sends no additional alert. Promotion requires at least 30 fully closed forward observations with positive mean R, PF above 1.15, and positive breadth across at least three asset groups.

