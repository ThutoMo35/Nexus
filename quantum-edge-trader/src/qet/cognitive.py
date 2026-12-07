"""Cognitive decision pipeline: hunter/gatherer evidence + memory + current signal gates."""
from __future__ import annotations
from qet.engine import Bar, detect_signal
from qet.hunter_gatherer import collect_market_intelligence
from qet.knowledge import seed_trading_knowledge

def evaluate_with_memory(bars: list[Bar], *, instrument: str, timeframe: str="M15",
                         memory=None, trend: str="neutral", session_ok: bool=True,
                         spread_ok: bool=True, news_blocked: bool=False,
                         profile_bias: str="neutral", require_retest: bool=False,
                         minimum_score: int=6, minimum_rr: float=1.8,
                         atr_multiple: float=1.3, session: str|None=None,
                         as_of: float|None=None) -> dict:
    """Only pass completed bars. Memory is capped context, never an execution command."""
    if memory is not None:\n        seed_trading_knowledge(memory)\n    context=collect_market_intelligence(bars,instrument=instrument,timeframe=timeframe,
                                        session=session,memory=memory,as_of=as_of)
    if not context.get("ready"):
        return {"signal":None,"context":context,"status":"insufficient_data"}
    signal=detect_signal(bars,minimum_score=minimum_score,minimum_rr=minimum_rr,
      atr_multiple=atr_multiple,trend=trend,session_ok=session_ok,spread_ok=spread_ok,
      news_blocked=news_blocked,profile_bias=profile_bias,require_retest=require_retest,
      memory_alignment=context["memory_alignment"])
    return {"signal":signal,"context":context,
      "status":"signal_candidate" if signal is not None else "no_signal"}
