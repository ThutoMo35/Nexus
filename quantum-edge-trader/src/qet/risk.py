"""Broker-independent sizing and account protection with strict input validation."""
from dataclasses import dataclass
from math import floor, isfinite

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
    values=(equity,entry,stop,tick_size,tick_value_per_lot,limits.risk_pct,
            limits.min_lot,limits.max_lot,limits.lot_step)
    if not all(isfinite(float(x)) for x in values): return 0.0
    if equity<=0 or tick_size<=0 or tick_value_per_lot<=0 or entry==stop: return 0.0
    if limits.risk_pct<=0 or limits.min_lot<=0 or limits.max_lot<limits.min_lot or limits.lot_step<=0: return 0.0
    cash=equity*limits.risk_pct/100
    loss=abs(entry-stop)/tick_size*tick_value_per_lot
    if not isfinite(loss) or loss<=0: return 0.0
    raw=min(limits.max_lot,cash/loss)
    stepped=floor((raw+1e-12)/limits.lot_step)*limits.lot_step
    return round(stepped,8) if stepped>=limits.min_lot else 0.0

def trading_allowed(*,execution_mode,live_enabled,demo_approved,daily_pnl_pct,
                    open_risk_pct,trades_today,limits:RiskLimits,kill_switch=False):
    if kill_switch: return False,"Emergency kill-switch active"
    if execution_mode=="live" and (not live_enabled or not demo_approved):
        return False,"Live execution locked: enablement and demo approval required"
    if execution_mode=="demo" and demo_approved is not True:
        return False,"Demo execution requires recorded demo approval"
    if daily_pnl_pct<=-limits.daily_loss_pct: return False,"Daily loss limit reached"
    if open_risk_pct+limits.risk_pct>limits.max_open_risk_pct: return False,"Open-risk ceiling reached"
    if trades_today>=limits.max_trades_per_day: return False,"Daily trade-count limit reached"
    if execution_mode not in ("paper","demo","live"): return False,"Unknown execution mode"
    return True,"Risk checks passed"
