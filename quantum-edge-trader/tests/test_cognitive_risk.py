from datetime import datetime, timezone, timedelta
from qet.cognitive import evaluate_with_memory
from qet.engine import Bar
from qet.memory import MemoryForest
from qet.risk import RiskLimits, size_lots, trading_allowed

def make_bars(n=40):
    start=datetime(2026,1,1,tzinfo=timezone.utc)
    bars=[]
    for i in range(n):
        p=2000+i*.05
        bars.append(Bar(start+timedelta(minutes=15*i),p,p+.4,p-.3,p+.1,100+i))
    return bars

def test_pipeline_records_episode_with_market_event_time(tmp_path):
    bars=make_bars()
    event_ts=bars[-1].time.timestamp()
    with MemoryForest(tmp_path/"m.sqlite") as memory:
        result=evaluate_with_memory(bars,instrument="XAUUSD",memory=memory)
        assert result["context"]["ready"]
        row=memory.db.execute("select created from memories where source='hunter_gatherer'").fetchone()
        assert row[0]==event_ts

def test_backtest_memory_cutoff_excludes_future_episode(tmp_path):
    bars=make_bars()
    with MemoryForest(tmp_path/"m.sqlite") as memory:
        evaluate_with_memory(bars,instrument="XAUUSD",memory=memory,
                             as_of=bars[-2].time.timestamp())
        assert memory.retrieve("XAUUSD",as_of=bars[-2].time.timestamp())==[]

def test_lot_sizing_rejects_invalid_inputs():
    limits=RiskLimits()
    assert size_lots(0,2000,1990,.01,1,limits)==0
    assert size_lots(10000,2000,1990,0,1,limits)==0
    assert size_lots(10000,2000,1990,.01,1,limits)>0

def test_demo_and_live_require_approval():
    limits=RiskLimits()
    common=dict(daily_pnl_pct=0,open_risk_pct=0,trades_today=0,limits=limits,kill_switch=False)
    assert not trading_allowed(execution_mode="demo",live_enabled=False,demo_approved=False,**common)[0]
    assert not trading_allowed(execution_mode="live",live_enabled=True,demo_approved=False,**common)[0]
    assert trading_allowed(execution_mode="live",live_enabled=True,demo_approved=True,**common)[0]
