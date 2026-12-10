# Qwen v9.2-fast research specification

Status: shadow research only. Qwen v9.1 remains unchanged and running.

## Objective

Increase the number of independently testable opportunities by adding a faster lane. A 100% return in three months is an evaluation statistic, not an optimization target or a promotion gate.

## Frozen candidate

- Family: horizontal breakout plus mandatory retest.
- Direction: long only in the first experiment; historical short evidence was negative.
- Context: aligned closed 1D and 4H trend; 1H must not oppose.
- Activation: closed displacement through the level, then a valid retest within eight closed 15-minute bars.
- Displacement: volume at least 1.2x average, or range at least 1.2 ATR with body at least 55%.
- Invalidation: structural stop, no farther than 3.5 ATR.
- Target: fixed 3R for the frozen comparison.
- Same-candle ambiguity: stop first.
- One active idea per instrument; correlated crypto risk is aggregated.
- Execution authority: false. No Demo or Live order may be placed.

## Existing evidence

The reusable historical V2 audit found 16 held-out horizontal-break/retest trades: 56.25% wins, +1.250R mean, PF 3.857. This is promising but too small to establish a durable edge. The broader held-out set had 87 trades, 32.18% wins, +0.191R mean and PF 1.281.

## Three-month feasibility

The current v9.1 final test produced 88 trades in about two years across 13 assets, roughly 11 trades per quarter. With +0.166R mean, doubling in 11 trades would require approximately 39% equity risk per trade under a smooth-expectancy approximation. This is incompatible with survival and is rejected.

Even the promising 16-trade subgroup cannot support a 100% claim. It must first reach at least 30 homogeneous forward closes with positive mean R, PF above 1.15 and positive breadth. Risk stays at or below 1% per idea during evaluation.

## Promotion decision

Not promoted. Implement as a separate signal-only shadow lane only after reconstructing a chronological multi-asset backtest with realistic fees, slippage, correlation clustering and rolling three-month returns. Do not select parameters by whether one historical quarter doubled.
