from datetime import datetime,timezone,timedelta
from qet.engine import Bar,two_candle_range,volume_profile
from qet.risk import RiskLimits,size_lots,trading_allowed
def bars():
    t=datetime.now(timezone.utc)
    return [Bar(t+timedelta(minutes=15*i),100,101+i*.01,99,100.5,100+i) for i in range(25)]
def test_range_uses_preceding_two_bars():
    x=bars(); h,l=two_candle_range(x)
    assert h==max(b.high for b in x[-3:-1])
    assert l==min(b.low for b in x[-3:-1])
def test_profile_has_valid_poc():
    p=volume_profile(bars())
    assert p["value_area_low"]<=p["poc"]<=p["value_area_high"]
def test_lot_sizing_bounded():
    x=size_lots(10000,2000,1990,.01,1,RiskLimits(max_lot=1))
    assert 0<=x<=1
def test_live_locked_by_default():
    ok,msg=trading_allowed(execution_mode="live",live_enabled=False,demo_approved=False,
      daily_pnl_pct=0,open_risk_pct=0,trades_today=0,limits=RiskLimits())
    assert not ok and "locked" in msg.lower()
