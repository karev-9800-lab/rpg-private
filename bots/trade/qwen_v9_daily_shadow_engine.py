"""Frozen v9.1 daily breakout setup for shadow observation only."""
from __future__ import annotations

from dataclasses import asdict, dataclass
from pathlib import Path
import sys
from typing import Any, Dict

ROOT=Path(__file__).resolve().parents[1]
try:
    import numpy as np
    import pandas as pd
except ModuleNotFoundError:
    sys.path.insert(0,str(ROOT/"work"/"qwen_bot_pkgs"))
    import numpy as np
    import pandas as pd


@dataclass(frozen=True)
class DailyShadowSignal:
    action: str
    status: str
    setup_bar_utc: str | None
    reference_entry: float | None
    stop_loss: float | None
    take_profit: float | None
    risk_reward: float
    validity_daily_bars: int
    reason: str
    patterns: tuple[str, ...]
    execution_authority: bool = False

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


class DailyBreakoutShadowEngine:
    """Exact signal definition selected by the v9.1 staged walk-forward."""

    LOOKBACK = 40
    VOLUME_MIN = 1.2
    VOLUME_MAX = 2.5
    BODY_MIN = 0.55
    STOP_ATR = 1.25
    TARGET_R = 2.0
    HOLD_BARS = 10

    @staticmethod
    def _empty(reason: str) -> DailyShadowSignal:
        return DailyShadowSignal("HOLD", "not_armed", None, None, None, None, 2.0, 10, reason, ())

    @staticmethod
    def _pattern_context(x: pd.DataFrame) -> tuple[str, ...]:
        """Describe geometry without granting it entry authority."""
        patterns=[]
        r=x.tail(60)
        close=float(r.Close.iloc[-1])
        if float(r.High.max()/r.Low.min()-1) >= .30:
            patterns.append("preceding_impulse_over_30pct")
        recent=r.tail(20); earlier=r.iloc[-60:-20]
        recent_width=float(recent.High.max()/recent.Low.min()-1)
        earlier_width=float(earlier.High.max()/earlier.Low.min()-1) if len(earlier) else np.nan
        if np.isfinite(earlier_width) and recent_width < .65*earlier_width:
            patterns.append("range_compression")
        if len(x)>=23:
            for j in (-2,-1):
                base=x.iloc[:j].tail(20) if j<0 else x.iloc[:j].tail(20)
                bar=x.iloc[j]
                if len(base)<20: continue
                upper=float(base.High.max()); lower=float(base.Low.min()); span=max(float(bar.High-bar.Low),1e-12)
                if float(bar.High)>upper and float(bar.Close)<upper and float(bar.High-bar.Close)/span>=.35:
                    patterns.append("upside_liquidity_sweep")
                if float(bar.Low)<lower and float(bar.Close)>lower and float(bar.Close-bar.Low)/span>=.35:
                    patterns.append("downside_liquidity_sweep")
        # Linear boundaries are context only; pivots/closed breakout still decide action.
        if len(recent)>=15:
            axis=np.arange(len(recent),dtype=float)
            hs=np.polyfit(axis,recent.High.to_numpy(float),1)[0]/close
            ls=np.polyfit(axis,recent.Low.to_numpy(float),1)[0]/close
            if hs<0 and ls>0: patterns.append("contracting_triangle_geometry")
            elif abs(hs)<.001 and ls>0: patterns.append("ascending_triangle_geometry")
            elif hs<0 and abs(ls)<.001: patterns.append("descending_triangle_geometry")
        return tuple(dict.fromkeys(patterns))

    def evaluate(self, data: pd.DataFrame) -> DailyShadowSignal:
        required={"Open","High","Low","Close","Volume"}
        if data is None or data.empty or not required.issubset(data.columns) or len(data) < 220:
            return self._empty("insufficient_native_daily_history")
        x=data.copy().sort_index()
        for col in required:
            x[col]=pd.to_numeric(x[col],errors="coerce")
        x=x.dropna(subset=list(required))
        if len(x) < 220:
            return self._empty("insufficient_clean_daily_history")

        c,h,l,o,v=x.Close,x.High,x.Low,x.Open,x.Volume
        ema50=c.ewm(span=50,adjust=False).mean()
        ema200=c.ewm(span=200,adjust=False).mean()
        prev=c.shift(1)
        tr=pd.concat([h-l,(h-prev).abs(),(l-prev).abs()],axis=1).max(axis=1)
        atr=tr.ewm(alpha=1/14,adjust=False,min_periods=14).mean()
        volume_ratio=v/v.rolling(20).mean().replace(0,np.nan)
        prior_high=h.shift(1).rolling(self.LOOKBACK).max()
        prior_low=l.shift(1).rolling(self.LOOKBACK).min()
        body_pos=(c-l)/(h-l).replace(0,np.nan)
        i=-1
        values=(c.iloc[i],ema50.iloc[i],ema200.iloc[i],atr.iloc[i],volume_ratio.iloc[i],body_pos.iloc[i],prior_high.iloc[i],prior_low.iloc[i])
        if not all(np.isfinite(z) for z in values):
            return self._empty("latest_features_unavailable")
        close=float(c.iloc[i]); risk=self.STOP_ATR*float(atr.iloc[i]); vr=float(volume_ratio.iloc[i]); bp=float(body_pos.iloc[i])
        patterns=self._pattern_context(x)
        volume_ok=self.VOLUME_MIN <= vr < self.VOLUME_MAX
        long_ok=(close>float(prior_high.iloc[i]) and close>float(ema50.iloc[i])>float(ema200.iloc[i]) and volume_ok and bp>=self.BODY_MIN)
        short_ok=(close<float(prior_low.iloc[i]) and close<float(ema50.iloc[i])<float(ema200.iloc[i]) and volume_ok and bp<=1-self.BODY_MIN)
        ts=pd.Timestamp(x.index[i])
        ts=ts.tz_localize("UTC") if ts.tzinfo is None else ts.tz_convert("UTC")
        if long_ok:
            return DailyShadowSignal("LONG","armed_for_next_daily_open",ts.isoformat(),close,close-risk,close+self.TARGET_R*risk,
                                     self.TARGET_R,self.HOLD_BARS,f"closed_40d_breakout; ema50>ema200; volume={vr:.2f}x; body={bp:.2f}",patterns)
        if short_ok:
            return DailyShadowSignal("SHORT","armed_for_next_daily_open",ts.isoformat(),close,close+risk,close-self.TARGET_R*risk,
                                     self.TARGET_R,self.HOLD_BARS,f"closed_40d_breakdown; ema50<ema200; volume={vr:.2f}x; body={bp:.2f}",patterns)
        return DailyShadowSignal("HOLD","not_armed",ts.isoformat(),close,None,None,self.TARGET_R,self.HOLD_BARS,
                                 f"no_closed_activation; volume={vr:.2f}x; body={bp:.2f}",patterns)
