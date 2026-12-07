"""Broker-independent lot sizing and account protection."""
from dataclasses import dataclass
from math import floor
@dataclass(frozen=True)
class RiskLimits:
    risk_pct: float=.25
    daily_loss_pct: float=1.0
    max_open_risk_pct: float=.75
    max_trades_per_day: int=4
    min_lot: float=.01
    max_lot: float=2.0
    lot_step: float=.01

def size_lots(equity,entry,stop,tick_size,tick_value_per_lot,limits:RiskLimits):
    if min(equity,tick_size,tick_value_per_lot)<=0 or entry==stop: return 0.0
    cash=equity*limits.risk_pct/100
    loss=abs(entry-stop)/tick_size*tick_value_per_lot
    raw=min(limits.max_lot,cash/loss) if loss>0 else 0
    stepped=floor(raw/limits.lot_step)*limits.lot_step
    return round(stepped,8) if stepped>=limits.min_lot else 0.0

def trading_allowed(*,execution_mode,live_enabled,demo_approved,daily_pnl_pct,
                    open_risk_pct,trades_today,limits:RiskLimits,kill_switch=False):
    if kill_switch: return False,"Emergency kill-switch active"
    if execution_mode=="live" and (not live_enabled or not demo_approved):
        return False,"Live execution locked: enablement and demo approval required"
    if daily_pnl_pct<=-limits.daily_loss_pct: return False,"Daily loss limit reached"
    if open_risk_pct+limits.risk_pct>limits.max_open_risk_pct: return False,"Open-risk ceiling reached"
    if trades_today>=limits.max_trades_per_day: return False,"Daily trade-count limit reached"
    if execution_mode not in ("paper","demo","live"): return False,"Unknown execution mode"
    return True,"Risk checks passed"
