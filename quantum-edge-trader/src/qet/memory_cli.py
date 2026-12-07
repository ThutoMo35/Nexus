"""QET memory inspection and recall commands."""
import json,typer
from rich import print
from qet.memory import MemoryForest
app=typer.Typer(no_args_is_help=True)
@app.command()
def toc():
    with MemoryForest() as db: print(db.table_of_contents())
@app.command()
def stats():
    with MemoryForest() as db: print(db.stats())
@app.command()
def recall(query:str,instrument:str|None=None,limit:int=10):
    with MemoryForest() as db:
        print(json.dumps(db.retrieve(query,instrument=instrument,limit=limit),indent=2,default=str))
if __name__=="__main__": app()
