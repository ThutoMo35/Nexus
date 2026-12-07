from qet.knowledge import seed_trading_knowledge
from qet.memory import MemoryForest

def test_trading_knowledge_seed_is_idempotent_and_links_long_long(tmp_path):
    with MemoryForest(tmp_path/"knowledge.sqlite") as memory:
        first=seed_trading_knowledge(memory)
        total=memory.stats()["total_memories"]
        second=seed_trading_knowledge(memory)
        assert first["knowledge_records"]==9
        assert first["inserted"]>0
        assert second["inserted"]==0
        assert memory.stats()["total_memories"]==total
        assert memory.stats()["by_horizon"]["long"]==9
        assert memory.stats()["by_horizon"]["long_long"]>0
        assert memory.stats()["associations"]>0
