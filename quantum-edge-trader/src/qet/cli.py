"""QET CLI."""
from pathlib import Path
import typer
from rich import print
app=typer.Typer(no_args_is_help=True)
@app.command()
def doctor():
    print("[bold green]QET core imports successfully[/bold green]")
    print(f"Package: {Path(__file__).resolve().parent}")
    try:
        import MetaTrader5
        print("MT5 optional package: installed")
    except ImportError: print("MT5 optional package: not installed")
    print("Execution mode: PAPER")
@app.command()
def demo():
    from datetime import datetime,timezone,timedelta
    from qet.engine import Bar,detect_signal
    now=datetime.now(timezone.utc); bars=[]; p=2000.
    for i in range(25):
        o=p; c=p+(.2 if i%2 else -.1)
        bars.append(Bar(now-timedelta(minutes=15*(25-i)),o,max(o,c)+.2,min(o,c)-.2,c,100+i)); p=c
    b=bars[-1]; bars[-1]=Bar(b.time,2001,2002,2000.8,2001.8,300)
    print("Synthetic data only; not a market test.")
    print(detect_signal(bars,minimum_score=1,trend="long",profile_bias="long"))
if __name__=="__main__": app()
