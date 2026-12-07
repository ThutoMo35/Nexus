from qet.memory import MemoryForest
def test_store_retrieve_and_toc(tmp_path):
    with MemoryForest(tmp_path/"brain.sqlite") as db:
        mid=db.remember(title="London liquidity sweep",content="XAUUSD buy-side liquidity grab then bearish displacement",
          tree="market_structure",branch="liquidity_sweeps",tags=["ICT","SMC"],
          instrument="XAUUSD",timeframe="M15",regime="distribution",session="London",importance=.9)
        found=db.retrieve("XAUUSD liquidity sweep distribution",instrument="XAUUSD",timeframe="M15")
        assert found and found[0]["id"]==mid
        assert db.table_of_contents()[0]["memory_count"]==1
def test_association_and_outcome(tmp_path):
    with MemoryForest(tmp_path/"brain.sqlite") as db:
        a=db.remember(title="Pattern A",content="breakout and retest",tree="setups",branch="breakout")
        b=db.remember(title="Pattern B",content="liquidity raid and reversal",tree="setups",branch="reversal")
        db.associate(a,b,"related_market_pattern",.8); db.update_outcome(a,outcome="win",pnl_r=1.8)
        result=db.retrieve("breakout retest")
        assert result[0]["outcome"]=="win" and result[0]["associations"][0]["id"]==b
def test_as_of_blocks_future_memories(tmp_path):
    with MemoryForest(tmp_path/"brain.sqlite") as db:
        db.remember(title="future breakout",content="future price structure")
        assert db.retrieve("future breakout",as_of=1)==[]
