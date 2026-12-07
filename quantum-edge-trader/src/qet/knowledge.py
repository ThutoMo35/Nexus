"""Curated, cautious trading knowledge catalogue; rules are hypotheses, not guarantees."""
from __future__ import annotations

KNOWLEDGE = [
 {"slug":"closed_range_break","title":"Closed-candle range break","tree":"setups","branch":"range_breakout",
  "content":"A breakout candidate requires a completed candle close beyond the preceding two-candle range plus a volatility-scaled buffer. A wick outside the range alone is not an entry. Confirm spread, displacement, session and risk before execution.",
  "tags":["breakout","range","close_confirmation","M15"],"confidence":0.72},
 {"slug":"liquidity_sweep","title":"Liquidity sweep and rejection","tree":"liquidity","branch":"sweeps",
  "content":"A sweep is an observed probe beyond a prior swing or range extreme followed by a close back through that level. Treat it as a liquidity event, not proof of institutional intent or an automatic reversal. Require structure confirmation.",
  "tags":["liquidity","sweep","reversal","SMC","ICT"],"confidence":0.68},
 {"slug":"market_structure","title":"BOS and CHOCH structure context","tree":"market_structure","branch":"BOS_CHOCH",
  "content":"Break of structure and change of character are swing-definition dependent. Define swing points consistently, use closed bars, and distinguish a structural close from a wick. Validate the rule by instrument and timeframe.",
  "tags":["BOS","CHOCH","structure","SMC","ICT"],"confidence":0.65},
 {"slug":"imbalance_context","title":"FVG and imbalance context","tree":"setups","branch":"fair_value_gap",
  "content":"A fair-value gap or displacement imbalance can identify an inefficient price area for later observation. It is not independently predictive. Record whether price revisits, rejects, fills or invalidates the zone.",
  "tags":["FVG","imbalance","displacement","ICT"],"confidence":0.58},
 {"slug":"volume_profile_proxy","title":"Tick-volume profile limitation","tree":"volume","branch":"profile",
  "content":"For spot FX and many CFDs, broker tick volume is a proxy for activity, not consolidated exchange-traded volume. A tick-volume POC/value area is a broker-feed approximation; compare feed stability and do not label it institutional order flow.",
  "tags":["volume_profile","tick_volume","POC","FX","CFD"],"confidence":0.9},
 {"slug":"session_validation","title":"Session and weekday validation","tree":"sessions","branch":"time_of_day",
  "content":"Session windows and weekday effects are broker-, symbol- and DST-dependent hypotheses. Measure spread, volatility, follow-through and expectancy separately by local session and weekday; do not assume a time window is profitable.",
  "tags":["sessions","weekday","volatility","spread","DST"],"confidence":0.85},
 {"slug":"risk_discipline","title":"Fixed fractional risk discipline","tree":"risk","branch":"position_sizing",
  "content":"Size from account equity, stop distance and broker tick value/contract metadata. Keep risk fixed or reduce it after drawdown; never increase size to recover losses. Enforce daily loss, open-risk, trade-count and kill-switch limits.",
  "tags":["risk","position_sizing","drawdown","kill_switch"],"confidence":0.95},
 {"slug":"news_execution","title":"News, spread and execution risk","tree":"execution","branch":"market_quality",
  "content":"Before routing an order, check scheduled high-impact events, current spread, slippage tolerance, symbol trading status, lot bounds and stop-distance rules. A signal is not an order; reconcile accepted, partial and filled states with broker positions.",
  "tags":["news","spread","slippage","execution","MT5"],"confidence":0.9},
 {"slug":"validation_no_leakage","title":"Walk-forward validation and leakage control","tree":"research","branch":"validation",
  "content":"Use chronological train/validation/test splits and walk-forward evaluation. Include realistic spread, commission, swaps and slippage. Calculate features only from data available at decision time; use memory event timestamps and as_of cutoffs to prevent look-ahead leakage.",
  "tags":["backtest","walk_forward","no_leakage","as_of","ML"],"confidence":0.95}
]

def seed_trading_knowledge(memory) -> dict:
    """Idempotently add durable rules and explicit long-long shared-concept associations."""
    ids={}
    inserted=0
    for item in KNOWLEDGE:
        source="qet_knowledge:"+item["slug"]
        row=memory.db.execute("SELECT id FROM memories WHERE source=? LIMIT 1",(source,)).fetchone()
        if row:
            ids[item["slug"]]=row["id"]
            continue
        ids[item["slug"]]=memory.remember(title=item["title"],content=item["content"],
          horizon="long",tree=item["tree"],branch=item["branch"],tags=item["tags"],
          confidence=item["confidence"],importance=0.9,source=source,
          metadata={"kind":"curated_trading_knowledge","version":"0.1.0"})
        inserted+=1
    associations=0
    for i,left in enumerate(KNOWLEDGE):
        for right in KNOWLEDGE[i+1:]:
            shared=sorted(set(left["tags"]) & set(right["tags"]))
            if not shared:
                continue
            slug="long_long:"+left["slug"]+":"+right["slug"]
            source="qet_knowledge:"+slug
            row=memory.db.execute("SELECT id FROM memories WHERE source=? LIMIT 1",(source,)).fetchone()
            if row:
                association_id=row["id"]
            else:
                association_id=memory.remember(title=f"{left['title']} ↔ {right['title']}",
                  content="Durable knowledge association through shared concepts: "+", ".join(shared),
                  horizon="long_long",tree="associative_index",branch="shared_concepts",
                  tags=shared,confidence=0.65,importance=0.7,source=source,
                  metadata={"left":left["slug"],"right":right["slug"]})
                inserted+=1
            memory.associate(association_id,ids[left["slug"]],"long_long_left",0.65)
            memory.associate(association_id,ids[right["slug"]],"long_long_right",0.65)
            associations+=1
    return {"knowledge_records":len(KNOWLEDGE),"inserted":inserted,"long_long_links":associations}
