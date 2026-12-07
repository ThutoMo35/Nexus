"""M15 two-closed-candle range breakout engine."""
from dataclasses import dataclass
from datetime import datetime
from statistics import mean
from typing import Sequence

@dataclass(frozen=True)
class Bar:
    time: datetime
    open: float
    high: float
    low: float
    close: float
    tick_volume: float = 0.0

@dataclass(frozen=True)
class Signal:
    side: str
    entry: float
    stop: float
    take_profit: float
    rr: float
    score: int
    range_high: float
    range_low: float
    reasons: tuple[str, ...]

def true_ranges(bars: Sequence[Bar]) -> list[float]:
    out=[]
    for i,b in enumerate(bars):
        prev=bars[i-1].close if i else b.close
        out.append(max(b.high-b.low,abs(b.high-prev),abs(b.low-prev)))
    return out

def atr(bars: Sequence[Bar], period: int=14) -> float:
    values=true_ranges(bars)
    return mean(values[-period:]) if values else 0.0

def two_candle_range(bars: Sequence[Bar]) -> tuple[float,float]:
    if len(bars)<3: raise ValueError("Need two range bars and one trigger bar")
    pair=bars[-3:-1]
    return max(x.high for x in pair),min(x.low for x in pair)

def detect_signal(bars: Sequence[Bar], *, minimum_score: int=6, minimum_rr: float=1.8,
                  atr_multiple: float=1.3, breakout_buffer_atr: float=.03,
                  trend: str="neutral", session_ok: bool=True, spread_ok: bool=True,
                  news_blocked: bool=False, profile_bias: str="neutral",
                  require_retest: bool=False, memory_alignment: float=0.0) -> Signal|None:
    if len(bars)<20 or not session_ok or not spread_ok or news_blocked: return None
    volatility=max(atr(bars[:-1],14),1e-9); buffer=volatility*breakout_buffer_atr
    if require_retest:
        # Two bars form the range, the penultimate bar breaks it, the final bar retests it.
        range_bars=bars[-4:-2]; breakout=bars[-2]; trigger=bars[-1]
        hi=max(x.high for x in range_bars); lo=min(x.low for x in range_bars)
        side="long" if breakout.close>hi+buffer else "short" if breakout.close<lo-buffer else ""
        if not side: return None
        level=hi if side=="long" else lo; tol=volatility*.15
        touched=trigger.low<=level+tol and trigger.high>=level-tol
        held=trigger.close>level if side=="long" else trigger.close<level
        if not touched or not held: return None
        reasons=["M15 range break followed by successful retest","retest close held breakout level"]
    else:
        hi,lo=two_candle_range(bars); trigger=bars[-1]
        side="long" if trigger.close>hi+buffer else "short" if trigger.close<lo-buffer else ""
        if not side: return None
        reasons=["M15 close outside two-candle range"]
    score=2
    if abs(trigger.close-trigger.open)>=volatility*.55:
        score+=1; reasons.append("displacement body")
    volumes=[b.tick_volume for b in bars[-21:-1] if b.tick_volume>0]
    if volumes and trigger.tick_volume>=mean(volumes)*1.25:
        score+=1; reasons.append("relative tick-volume expansion")
    if trend==side: score+=2; reasons.append("higher-timeframe trend aligned")
    elif trend in ("long","short") and trend!=side:
        score-=2; reasons.append("countertrend penalty")
    if profile_bias==side: score+=1; reasons.append("volume-profile bias aligned")
    elif profile_bias in ("long","short") and profile_bias!=side:
        score-=1; reasons.append("profile conflict")
    # Historical memory is a capped context feature; it cannot create a signal or bypass filters.
    alignment=max(-1.0,min(1.0,float(memory_alignment)))
    if alignment>=0.5: score+=1; reasons.append("historical memory modestly supports setup")
    elif alignment<=-0.5: score-=1; reasons.append("historical memory warns of adverse outcomes")
    if score<minimum_score: return None
    entry=trigger.close
    distance=max(volatility*atr_multiple,abs(entry-hi) if side=="long" else abs(lo-entry))
    stop=entry-distance if side=="long" else entry+distance
    target=entry+distance*minimum_rr if side=="long" else entry-distance*minimum_rr
    return Signal(side,entry,stop,target,minimum_rr,score,hi,lo,tuple(reasons))

def liquidity_sweep(bars: Sequence[Bar], lookback: int=20) -> str|None:
    if len(bars)<lookback+1: return None
    prior=bars[-lookback-1:-1]; last=bars[-1]
    h=max(b.high for b in prior); l=min(b.low for b in prior)
    if last.high>h and last.close<h: return "buy_side_liquidity_sweep"
    if last.low<l and last.close>l: return "sell_side_liquidity_sweep"
    return None

def volume_profile(bars: Sequence[Bar], bins: int=24) -> dict:
    if bins < 1: raise ValueError("bins must be at least 1")
    if not bars: return {"poc":None,"value_area_low":None,"value_area_high":None}
    low=min(b.low for b in bars); high=max(b.high for b in bars)
    if high<=low: return {"poc":low,"value_area_low":low,"value_area_high":high}
    width=(high-low)/bins; hist=[0.0]*bins
    for b in bars:
        idx=min(bins-1,max(0,int((((b.high+b.low+b.close)/3)-low)/width)))
        hist[idx]+=max(0.0,b.tick_volume)
    poc=max(range(bins),key=hist.__getitem__); left=right=poc
    mass=hist[poc]; target=sum(hist)*.70
    while mass<target and (left>0 or right<bins-1):
        lv=hist[left-1] if left>0 else -1; rv=hist[right+1] if right<bins-1 else -1
        if rv>=lv and right<bins-1: right+=1; mass+=hist[right]
        elif left>0: left-=1; mass+=hist[left]
        else: break
    return {"poc":low+(poc+.5)*width,"value_area_low":low+left*width,
            "value_area_high":low+(right+1)*width}
