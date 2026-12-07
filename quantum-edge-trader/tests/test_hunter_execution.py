from datetime import datetime, timezone, timedelta
from qet.engine import Bar, detect_signal
from qet.hunter_gatherer import classify_regime, collect_market_intelligence
from qet.memory import MemoryForest
from qet.execution import ExecutionGateway

def bars_fixture(n=40):
    now=datetime(2026,1,1,tzinfo=timezone.utc)
    out=[]
    for i in range(n):
        p=2000+i*.05
        out.append(Bar(now+timedelta(minutes=15*i),p,p+.4,p-.3,p+.1,100+i))
    return out

def test_hunter_gatherer_classifies_and_collects(tmp_path):
    bars=bars_fixture()
    assert classify_regime(bars) in {"trend_up","range_or_accumulation","high_volatility"}
    with MemoryForest(tmp_path/"brain.sqlite") as memory:
        result=collect_market_intelligence(bars,instrument="XAUUSD",memory=memory)
        assert result["ready"] is True
        assert result["episode"]["instrument"]=="XAUUSD"
        assert memory.stats()["total_memories"]==1

def test_hunter_gatherer_requires_enough_bars():
    assert collect_market_intelligence(bars_fixture(10),instrument="EURUSD")["ready"] is False

class FakeAdapter:
    def __init__(self): self.calls=0
    def place_market_order(self,**kwargs): self.calls+=1; return "ticket-1"

def test_execution_paper_never_calls_broker():
    adapter=FakeAdapter(); gateway=ExecutionGateway(adapter)
    result=gateway.execute(symbol="XAUUSD",side="long",volume=.01,stop_loss=1990,
                           take_profit=2020,mode="paper")
    assert result.accepted and result.status=="simulated" and adapter.calls==0

def test_execution_demo_and_live_gates():
    adapter=FakeAdapter(); gateway=ExecutionGateway(adapter)
    args=dict(symbol="EURUSD",side="short",volume=.01,stop_loss=1.1,take_profit=1.05)
    assert not gateway.execute(**args,mode="demo",account_is_demo=False).accepted
    assert gateway.execute(**args,mode="demo",account_is_demo=True).accepted
    assert not gateway.execute(**args,mode="live",live_enabled=True,
                               demo_approved=False,account_is_demo=False).accepted
    assert gateway.execute(**args,mode="live",live_enabled=True,
                           demo_approved=True,account_is_demo=False).accepted

def test_execution_kill_switch_and_invalid_order():
    adapter=FakeAdapter(); gateway=ExecutionGateway(adapter)
    args=dict(symbol="XAUUSD",side="long",volume=.01,stop_loss=1990,take_profit=2020)
    assert not gateway.execute(**args,kill_switch=True).accepted
    assert not gateway.execute(**{**args,"volume":0}).accepted
    assert adapter.calls==0

def test_signal_rejects_insufficient_or_blocked_data():
    assert detect_signal(bars_fixture(10)) is None
    assert detect_signal(bars_fixture(),session_ok=False) is None

def test_guarded_execution_blocks_daily_loss_before_broker_call():
    from qet.risk import RiskLimits
    adapter=FakeAdapter(); gateway=ExecutionGateway(adapter)
    result=gateway.execute_guarded(symbol="XAUUSD",side="long",volume=.01,
      stop_loss=1990,take_profit=2020,daily_pnl_pct=-1.0,open_risk_pct=0,
      trades_today=0,limits=RiskLimits(),mode="paper")
    assert not result.accepted and result.status=="blocked"
    assert adapter.calls==0
