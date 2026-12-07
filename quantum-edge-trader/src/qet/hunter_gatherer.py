"""Hunter/gatherer market intelligence: observe, classify, index and recall episodes."""
from __future__ import annotations
from statistics import mean, pstdev
from datetime import datetime, timezone
from typing import Sequence
from qet.engine import Bar, atr, liquidity_sweep, volume_profile

def classify_regime(bars: Sequence[Bar]) -> str:
    if len(bars) < 20:
        return "unknown"
    sample=list(bars[-20:])
    closes=[b.close for b in sample]
    drift=(closes[-1]-closes[0]) / max(abs(closes[0]),1e-12)
    ranges=[max(0.0,b.high-b.low) for b in sample]
    avg_range=mean(ranges) if ranges else 0.0
    dispersion=pstdev(closes) if len(closes)>1 else 0.0
    normalized=dispersion/max(abs(mean(closes)),1e-12)
    if abs(drift) > max(0.0015, normalized*0.65):
        return "trend_up" if drift>0 else "trend_down"
    if avg_range > max(atr(sample,14)*1.35,1e-12):
        return "high_volatility"
    return "range_or_accumulation"

def collect_market_intelligence(bars: Sequence[Bar], *, instrument: str,
                                timeframe: str="M15", session: str|None=None,
                                memory=None, as_of: float|None=None) -> dict:
    """Return evidence/context only; never places orders or predicts guaranteed direction."""
    if len(bars)<20:
        return {"ready":False,"reason":"Need at least 20 completed bars"}
    closed=list(bars)
    latest=closed[-1]
    regime=classify_regime(closed)
    sweep=liquidity_sweep(closed)
    profile=volume_profile(closed[-48:])
    recent=closed[-5:]
    up=sum(1 for b in recent if b.close>b.open)
    down=sum(1 for b in recent if b.close<b.open)
    direction="long" if up>down else "short" if down>up else "neutral"
    volatility=atr(closed,14)
    displacement=abs(latest.close-latest.open)/max(volatility,1e-12)
    relative_volume=0.0
    vols=[b.tick_volume for b in closed[-21:-1] if b.tick_volume>0]
    if vols:
        relative_volume=latest.tick_volume/max(mean(vols),1e-12)
    episode={
      "instrument":instrument,"timeframe":timeframe,"regime":regime,"session":session,
      "sweep":sweep,"direction":direction,"displacement_atr":round(displacement,4),
      "relative_tick_volume":round(relative_volume,4),"profile":profile,
      "bar_time":latest.time.isoformat()
    }
    memory_matches=[]
    memory_alignment=0.0
    if memory is not None:
        title=f"{instrument} {timeframe} {regime} {sweep or 'no_sweep'}"
        content=("Market episode: "+str(episode))
        event_time=latest.time\n        if event_time.tzinfo is None: event_time=event_time.replace(tzinfo=timezone.utc)\n        event_ts=event_time.timestamp()\n        current_id=memory.remember(title=title,content=content,horizon="short",
          tree="market_structure",branch=(sweep or regime),tags=[regime,sweep or "no_sweep",direction],
          instrument=instrument,timeframe=timeframe,regime=regime,session=session,
          confidence=0.5,importance=min(1.0,0.35+min(displacement,2.0)*0.2),
          source="hunter_gatherer",metadata=episode,created_at=event_ts)
        memory_matches=memory.retrieve(
          f"{instrument} {timeframe} {regime} {sweep or ''} {direction}",
          instrument=instrument,timeframe=timeframe,regime=regime,session=session,
          limit=8,as_of=(as_of if as_of is not None else event_ts)
        )
        # Only already-observed outcomes count. Keep the memory contribution small.
        evidence=[m for m in memory_matches if m.get("outcome") in ("win","loss","validated")]
        if evidence:
            mean_r=mean(float(m.get("pnl_r") or 0.0) for m in evidence)
            memory_alignment=max(-1.0,min(1.0,mean_r/2.0))
        # Create an explicit short-to-long association, not a trade instruction.
        for item in memory_matches:
            if item["horizon"]=="long" and item["id"]!=current_id:
                memory.associate(current_id,item["id"],"long_short_pattern_match",
                                 min(1.0,max(0.0,item["relevance"])))
    return {"ready":True,"episode":episode,"regime":regime,"liquidity_event":sweep,
      "directional_context":direction,"displacement_atr":round(displacement,4),
      "relative_tick_volume":round(relative_volume,4),"volume_profile":profile,
      "memory_matches":memory_matches,"memory_alignment":round(memory_alignment,4),
      "caution":"Evidence/context only. Confirm with current price, spread, session and risk gates."}
