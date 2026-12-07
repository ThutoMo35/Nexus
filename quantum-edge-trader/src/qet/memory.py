"""Brain-inspired local memory forest. SQLite + optional FTS5; standard library only."""
from __future__ import annotations
import json, math, re, sqlite3, time, uuid
from pathlib import Path
from typing import Any
TOKEN_RE=re.compile(r"[a-z0-9_./-]+",re.I)
def tokens(value: str) -> set[str]:
    return {x.lower() for x in TOKEN_RE.findall(value or "") if len(x)>1}

class MemoryForest:
    """Four horizons: short, long, long-short associative, long-long associative."""
    def __init__(self,path=None):
        project_root=Path(__file__).resolve().parents[2]
        self.path=Path(path) if path is not None else project_root/"data/memory/qet_memory.sqlite3"
        self.path.parent.mkdir(parents=True,exist_ok=True)
        self.db=sqlite3.connect(self.path); self.db.row_factory=sqlite3.Row; self._init()
    def __enter__(self): return self
    def __exit__(self,*args): self.close()
    def close(self): self.db.close()
    def _init(self):
        self.db.executescript("""
        PRAGMA journal_mode=WAL;
        PRAGMA foreign_keys=ON;
        CREATE TABLE IF NOT EXISTS memories(
          id TEXT PRIMARY KEY, created REAL NOT NULL, updated REAL NOT NULL,
          horizon TEXT NOT NULL, tree TEXT NOT NULL, branch TEXT NOT NULL,
          title TEXT NOT NULL, content TEXT NOT NULL, tags TEXT NOT NULL,
          instrument TEXT, timeframe TEXT, regime TEXT, session TEXT,
          outcome TEXT, pnl_r REAL, confidence REAL NOT NULL DEFAULT .5,
          importance REAL NOT NULL DEFAULT .5, access_count INTEGER NOT NULL DEFAULT 0,
          source TEXT NOT NULL DEFAULT 'system', metadata TEXT NOT NULL DEFAULT '{}');
        CREATE INDEX IF NOT EXISTS idx_memory_horizon ON memories(horizon,created);
        CREATE INDEX IF NOT EXISTS idx_memory_tree ON memories(tree,branch);
        CREATE INDEX IF NOT EXISTS idx_memory_market ON memories(instrument,timeframe,regime,session);
        CREATE TABLE IF NOT EXISTS links(
          source_id TEXT NOT NULL REFERENCES memories(id) ON DELETE CASCADE,
          target_id TEXT NOT NULL REFERENCES memories(id) ON DELETE CASCADE,
          relation TEXT NOT NULL, weight REAL NOT NULL DEFAULT .5,
          PRIMARY KEY(source_id,target_id,relation));
        CREATE TABLE IF NOT EXISTS toc(
          tree TEXT NOT NULL, branch TEXT NOT NULL, description TEXT NOT NULL,
          memory_count INTEGER NOT NULL DEFAULT 0, updated REAL NOT NULL,
          PRIMARY KEY(tree,branch));
        """)
        try:
            self.db.execute("CREATE VIRTUAL TABLE IF NOT EXISTS memory_fts USING fts5(memory_id UNINDEXED,title,content,tags,tree,branch,instrument,regime)")
            self.fts=True
        except sqlite3.OperationalError: self.fts=False
        self.db.commit()
    def remember(self,*,title,content,horizon="short",tree="market",branch="unclassified",
                 tags=None,instrument=None,timeframe=None,regime=None,session=None,
                 outcome=None,pnl_r=None,confidence=.5,importance=.5,source="system",metadata=None,created_at=None):
        if horizon not in {"short","long","long_short","long_long"}:
            raise ValueError("horizon must be short, long, long_short, or long_long")
        now=float(created_at) if created_at is not None else time.time()
        mid=uuid.uuid4().hex; taglist=sorted(set(tags or []))
        self.db.execute("""INSERT INTO memories
          (id,created,updated,horizon,tree,branch,title,content,tags,instrument,timeframe,regime,
           session,outcome,pnl_r,confidence,importance,source,metadata)
          VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
          (mid,now,now,horizon,tree,branch,title,content,json.dumps(taglist),instrument,timeframe,
           regime,session,outcome,pnl_r,max(0,min(1,float(confidence))),
           max(0,min(1,float(importance))),source,json.dumps(metadata or {},default=str)))
        if self.fts:
            self.db.execute("INSERT INTO memory_fts VALUES(?,?,?,?,?,?,?,?)",
              (mid,title,content," ".join(taglist),tree,branch,instrument or "",regime or ""))
        self.db.execute("""INSERT INTO toc VALUES(?,?,?,1,?)
          ON CONFLICT(tree,branch) DO UPDATE SET memory_count=memory_count+1,updated=excluded.updated""",
          (tree,branch,tree+" / "+branch,now))
        self.db.commit(); return mid
    def associate(self,source_id,target_id,relation="similar_pattern",weight=.5):
        if source_id==target_id: return
        self.db.execute("""INSERT INTO links VALUES(?,?,?,?)
          ON CONFLICT(source_id,target_id,relation) DO UPDATE SET weight=excluded.weight""",
          (source_id,target_id,relation,max(0,min(1,float(weight)))))
        self.db.commit()
    def update_outcome(self,memory_id,*,outcome,pnl_r=None,confidence=None):
        fields=["outcome=?","pnl_r=?","updated=?"]; vals=[outcome,pnl_r,time.time()]
        if confidence is not None: fields.append("confidence=?"); vals.append(max(0,min(1,float(confidence))))
        vals.append(memory_id)
        cur=self.db.execute("UPDATE memories SET "+",".join(fields)+" WHERE id=?",vals)
        if not cur.rowcount: raise KeyError(memory_id)
        self.db.commit()
    def _candidate_rows(self,query,limit):
        if self.fts and tokens(query):
            match=" OR ".join('"'+t+'"' for t in sorted(tokens(query))[:12])
            try:
                rows=self.db.execute("""SELECT m.* FROM memory_fts f JOIN memories m ON m.id=f.memory_id
                  WHERE memory_fts MATCH ? ORDER BY bm25(memory_fts) LIMIT ?""",(match,limit*4)).fetchall()
                if rows: return rows
            except sqlite3.OperationalError: pass
        return self.db.execute("SELECT * FROM memories ORDER BY created DESC LIMIT ?",(limit*8,)).fetchall()
    def retrieve(self,query,*,instrument=None,timeframe=None,regime=None,session=None,
                 horizons=None,limit=10,as_of=None):
        qtokens=tokens(query); allowed=set(horizons or {"short","long","long_short","long_long"})
        now=float(as_of if as_of is not None else time.time()); scored=[]
        for row in self._candidate_rows(query,max(limit,10)):
            if row["horizon"] not in allowed or row["created"]>now: continue
            body=" ".join([row["title"],row["content"],row["tree"],row["branch"],
              row["instrument"] or "",row["regime"] or "",row["session"] or "",
              " ".join(json.loads(row["tags"]))])
            overlap=len(qtokens&tokens(body))/max(1,len(qtokens))
            exact=sum(1 for f,v in (("instrument",instrument),("timeframe",timeframe),("regime",regime),("session",session)) if v and row[f]==v)
            mismatch=sum(1 for f,v in (("instrument",instrument),("timeframe",timeframe),("regime",regime)) if v and row[f] not in (None,v))
            age=max(0,(now-row["created"])/86400); decay=math.exp(-age/(2 if row["horizon"]=="short" else 180))
            bonus=.08 if row["outcome"] in ("win","validated","useful") else 0
            score=.48*overlap+.24*(exact/4)+.12*row["confidence"]+.10*row["importance"]+.06*decay+bonus-.18*mismatch
            if score>.015: scored.append((score,row))
        scored.sort(key=lambda x:x[0],reverse=True); results=[]
        for score,row in scored[:limit]:
            self.db.execute("UPDATE memories SET access_count=access_count+1 WHERE id=?",(row["id"],))
            item=dict(row); item["tags"]=json.loads(item["tags"]); item["metadata"]=json.loads(item["metadata"])
            item["relevance"]=round(score,4)
            item["associations"]=[dict(x) for x in self.db.execute("""
              SELECT l.relation,l.weight,m.id,m.title,m.horizon,m.tree,m.branch
              FROM links l JOIN memories m ON m.id=l.target_id WHERE l.source_id=?
              UNION ALL SELECT l.relation,l.weight,m.id,m.title,m.horizon,m.tree,m.branch
              FROM links l JOIN memories m ON m.id=l.source_id WHERE l.target_id=? LIMIT 8""",(row["id"],row["id"]))]
            results.append(item)
        self.db.commit(); return results
    def consolidate(self,short_age_hours=24,min_importance=.35):
        cutoff=time.time()-short_age_hours*3600
        rows=self.db.execute("""SELECT * FROM memories WHERE horizon='short' AND created<?
          AND importance>=? AND outcome IS NOT NULL""",(cutoff,min_importance)).fetchall()
        promoted=0
        for r in rows:
            source="consolidation:"+r["id"]
            if self.db.execute("SELECT 1 FROM memories WHERE source=?",(source,)).fetchone(): continue
            self.remember(title=r["title"],content=r["content"],horizon="long",tree=r["tree"],
              branch=r["branch"],tags=json.loads(r["tags"]),instrument=r["instrument"],
              timeframe=r["timeframe"],regime=r["regime"],session=r["session"],outcome=r["outcome"],
              pnl_r=r["pnl_r"],confidence=r["confidence"],importance=r["importance"],
              source=source,metadata=json.loads(r["metadata"]))
            promoted+=1
        return promoted
    def table_of_contents(self):
        return [dict(r) for r in self.db.execute("SELECT * FROM toc ORDER BY tree,branch")]
    def stats(self):
        counts={r["horizon"]:r["n"] for r in self.db.execute("SELECT horizon,COUNT(*) n FROM memories GROUP BY horizon")}
        return {"total_memories":sum(counts.values()),"by_horizon":counts,
          "trees":self.db.execute("SELECT COUNT(DISTINCT tree) FROM memories").fetchone()[0],
          "associations":self.db.execute("SELECT COUNT(*) FROM links").fetchone()[0],"fts5_enabled":self.fts}
