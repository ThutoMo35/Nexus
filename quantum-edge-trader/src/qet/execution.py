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
    def execute_guarded(self, *, symbol: str, side: str, volume: float,
                        stop_loss: float, take_profit: float, daily_pnl_pct: float,
                        open_risk_pct: float, trades_today: int, limits,
                        mode: str="paper", live_enabled: bool=False,
                        demo_approved: bool=False, account_is_demo: bool|None=None,
                        kill_switch: bool=False) -> ExecutionResult:
        from qet.risk import trading_allowed
        allowed,reason=trading_allowed(execution_mode=mode,live_enabled=live_enabled,
          demo_approved=demo_approved,daily_pnl_pct=daily_pnl_pct,
          open_risk_pct=open_risk_pct,trades_today=trades_today,
          limits=limits,kill_switch=kill_switch)
        if not allowed:
            return ExecutionResult(False,mode,"blocked",message=reason)
        return self.execute(symbol=symbol,side=side,volume=volume,stop_loss=stop_loss,
          take_profit=take_profit,mode=mode,live_enabled=live_enabled,
          demo_approved=demo_approved,account_is_demo=account_is_demo,
          kill_switch=kill_switch)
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

class MT5OrderAdapter:
    """Optional MT5 market-order adapter. Instantiate only after MT5Adapter.connect()."""
    def __init__(self, mt5):
        self.mt5=mt5
    def account_is_demo(self):
        account=self.mt5.account_info()
        if account is None: raise RuntimeError(f"MT5 account_info failed: {self.mt5.last_error()}")
        return account.trade_mode==self.mt5.ACCOUNT_TRADE_MODE_DEMO
    def place_market_order(self, *, symbol, side, volume, stop_loss, take_profit):
        info=self.mt5.symbol_info(symbol)
        if info is None: raise RuntimeError(f"Unknown broker symbol: {symbol}")
        if not info.visible and not self.mt5.symbol_select(symbol,True):
            raise RuntimeError(f"Could not select {symbol}: {self.mt5.last_error()}")
        tick=self.mt5.symbol_info_tick(symbol)
        if tick is None: raise RuntimeError(f"No current tick for {symbol}")
        step=float(info.volume_step); minimum=float(info.volume_min); maximum=float(info.volume_max)
        if volume<minimum or volume>maximum or step<=0:
            raise ValueError("Requested volume is outside broker limits")
        if abs(round(volume/step)*step-volume)>max(1e-8,step*1e-6):
            raise ValueError("Volume does not match broker lot step")
        is_buy=side=="long"
        price=float(tick.ask if is_buy else tick.bid)
        if (is_buy and not (stop_loss<price<take_profit)) or (not is_buy and not (take_profit<price<stop_loss)):
            raise ValueError("Stop-loss/take-profit are on the wrong side of market price")
        request={"action":self.mt5.TRADE_ACTION_DEAL,"symbol":symbol,"volume":float(volume),
          "type":self.mt5.ORDER_TYPE_BUY if is_buy else self.mt5.ORDER_TYPE_SELL,
          "price":price,"sl":float(stop_loss),"tp":float(take_profit),"deviation":20,
          "magic":777999,"comment":"QET guarded execution","type_time":self.mt5.ORDER_TIME_GTC,
          "type_filling":self.mt5.ORDER_FILLING_IOC}
        result=self.mt5.order_send(request)
        if result is None: raise RuntimeError(f"MT5 order_send returned None: {self.mt5.last_error()}")
        accepted={self.mt5.TRADE_RETCODE_DONE,self.mt5.TRADE_RETCODE_PLACED}
        if result.retcode not in accepted:
            raise RuntimeError(f"MT5 rejected order retcode={result.retcode}, comment={result.comment}")
        return getattr(result,"order",None) or getattr(result,"deal",None) or "accepted"
