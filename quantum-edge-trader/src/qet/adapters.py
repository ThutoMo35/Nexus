"""Lazy optional MT5 and local MT4 bridge adapters."""
import json
from urllib.request import Request,urlopen
class MT5Adapter:
    def __init__(self): self.mt5=None
    def connect(self,**kwargs):
        try: import MetaTrader5 as mt5
        except ImportError as exc: raise RuntimeError("Install QET [mt5] inside its Windows venv") from exc
        self.mt5=mt5
        if not mt5.initialize(**kwargs): raise RuntimeError(f"MT5 initialize failed: {mt5.last_error()}")
        return mt5.account_info()
    def bars(self,symbol,count=300,timeframe=None):
        if self.mt5 is None: raise RuntimeError("Connect first")
        tf=timeframe or self.mt5.TIMEFRAME_M15
        data=self.mt5.copy_rates_from_pos(symbol,tf,0,count)
        if data is None: raise RuntimeError(f"MT5 rates failed: {self.mt5.last_error()}")
        return data
    def shutdown(self):
        if self.mt5: self.mt5.shutdown(); self.mt5=None
class MT4BridgeAdapter:
    """Requires a separately compiled local MT4 EA exposing /health and data endpoints."""
    def __init__(self,base_url="http://127.0.0.1:8765",timeout=3):
        self.base_url=base_url.rstrip("/"); self.timeout=timeout
    def request(self,path,payload=None):
        body=None if payload is None else json.dumps(payload).encode()
        req=Request(self.base_url+path,data=body,headers={"Content-Type":"application/json"},
                    method="GET" if body is None else "POST")
        with urlopen(req,timeout=self.timeout) as r: return json.loads(r.read().decode())
    def health(self): return self.request("/health")
