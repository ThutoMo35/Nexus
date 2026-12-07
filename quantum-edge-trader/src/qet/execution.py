"""Explicitly gated paper/demo/live execution boundary."""
from __future__ import annotations
from dataclasses import dataclass
from typing import Protocol

@dataclass(frozen=True)
class ExecutionResult:
    accepted: bool
    mode: str
    status: str
    order_id: str|int|None = None
    message: str = ""

class OrderAdapter(Protocol):
    def place_market_order(self, *, symbol: str, side: str, volume: float,
                           stop_loss: float, take_profit: float) -> str|int: ...

class ExecutionGateway:
    """Paper is local; demo requires a confirmed demo account; live needs two explicit gates."""
    def __init__(self, adapter: OrderAdapter|None=None):
        self.adapter=adapter
    def execute(self, *, symbol: str, side: str, volume: float, stop_loss: float,
                take_profit: float, mode: str="paper", live_enabled: bool=False,
                demo_approved: bool=False, account_is_demo: bool|None=None,
                kill_switch: bool=False) -> ExecutionResult:
        if kill_switch:
            return ExecutionResult(False,mode,"blocked",message="Emergency kill-switch active")
        if side not in ("long","short") or volume<=0 or stop_loss<=0 or take_profit<=0:
            return ExecutionResult(False,mode,"rejected",message="Invalid side, volume, stop or target")
        if mode=="paper":
            return ExecutionResult(True,mode,"simulated",message="Paper order accepted; no broker call made")
        if mode=="demo":
            if account_is_demo is not True:
                return ExecutionResult(False,mode,"blocked",message="Demo mode requires positively verified demo account")
        elif mode=="live":
            if not live_enabled or not demo_approved:
                return ExecutionResult(False,mode,"blocked",message="Live mode requires explicit enablement and recorded demo approval")
            if account_is_demo is not False:
                return ExecutionResult(False,mode,"blocked",message="Live mode requires positively verified non-demo account")
        else:
            return ExecutionResult(False,mode,"rejected",message="Mode must be paper, demo or live")
        if self.adapter is None:
            return ExecutionResult(False,mode,"unavailable",message="No broker order adapter configured")
        try:
            order_id=self.adapter.place_market_order(symbol=symbol,side=side,volume=volume,
                                                       stop_loss=stop_loss,take_profit=take_profit)
            return ExecutionResult(True,mode,"submitted",order_id=order_id,message="Broker accepted submission; reconcile fill and position state")
        except Exception as exc:
            return ExecutionResult(False,mode,"error",message=f"Broker submission failed: {type(exc).__name__}: {exc}")
