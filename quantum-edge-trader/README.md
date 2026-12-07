# Quantum Edge Trader (QET) 0.1.0

Local-first M15 trading research and execution framework. Includes two-closed-candle range breakout, session filters, SMC/ICT-style context, tick-volume profile approximation, risk sizing, paper mode and optional MT5/MT4 adapters.

Safety: no strategy guarantees profit. Paper mode is default; live execution is locked until explicitly enabled and demo-approved. MT5 Python integration is Windows/terminal dependent. MT4 requires a separately installed local EA bridge. Never commit credentials.

## Strategy
- On a completed M15 candle, define range from the two immediately preceding completed candles.
- Wait for a close outside that range; wick-only sweeps are context, not entries.
- Score displacement, relative tick volume, HTF trend, session, profile bias and retest.
- Calculate invalidation/ATR stop, R-multiple target and broker-metadata-based lot sizing.
- Reject poor sessions, spread, news blocks, daily loss breaches and excessive exposure.

## Botswana time
Default timezone Africa/Gaborone (UTC+2). Observation anchors: 05:30 and 14:00. These are monitoring anchors, not guaranteed profitable times. London/New York windows and UK daylight-saving conversion can be configured separately. Weekday heuristics are starting hypotheses and must be validated per symbol/broker.

## Install
Run python bootstrap.py (Windows) or python3 bootstrap.py (Linux/macOS). It creates .venv and installs only into that environment. Then run:
- python -m qet.cli doctor
- python -m qet.cli demo
- python -m pytest
- qet-memory stats
- qet-memory toc
- qet-memory recall "XAUUSD distribution liquidity sweep"

MT5 optional install: python -m pip install -e ".[mt5]" from inside the venv on Windows.
MT4: install and compile the bridge EA in MetaEditor, enable local WebRequest, and run the bridge service.

## Defaults
Symbols XAUUSD/EURUSD; M15; risk 0.25%; daily stop 1%; target 1.8R; ATR stop 1.3; minimum score 6/10; paper execution.

## Brain-inspired memory forest
A local SQLite memory system stores short-term episodes, long-term knowledge, long-short associations and long-long associations. Memories are indexed by a hierarchical tree/branch table of contents and retrieved by text relevance, instrument, timeframe, regime, session, confidence, importance, recency and recorded outcome. Associations connect related episodes. Outcome feedback and controlled consolidation promote significant short-term experiences into durable knowledge. Use qet-memory toc, qet-memory stats and qet-memory recall. Backtests must use decision-time cutoffs to prevent future-memory leakage. Memory is evidence, never an override for risk controls.

## Trading knowledge forest
The built-in knowledge catalogue covers closed-range breakouts, liquidity sweeps, BOS/CHOCH, FVG context, tick-volume limitations, session validation, fixed-fractional risk, news/execution quality and walk-forward/no-leakage validation. It is seeded idempotently into long-term memory. Shared concepts create explicit long-long associative records; current episodes can link to durable patterns through long-short associations.

## Hunter/gatherer intelligence
The optional `qet.hunter_gatherer.collect_market_intelligence` module collects completed-bar evidence: regime, liquidity sweep, displacement, relative tick volume and a tick-volume profile. When supplied a `MemoryForest`, it records the episode and recalls similar historical episodes. Memory outcomes provide only a capped context adjustment; they cannot create a trade, bypass session/spread/news checks or override risk limits. Retrieval in backtests must pass the decision timestamp as `as_of`. This is a heuristic classifier, not a predictive guarantee.

## Execution modes
`ExecutionGateway` supports paper, demo and live routing. Paper mode never calls a broker. Demo mode requires a positively verified demo account. Live mode requires both `live_enabled=true` and `demo_approved=true`, plus a positively verified non-demo account. The MT5 order adapter validates symbol availability, volume bounds/step and stop/target direction before submission. Keep configuration in paper mode until you have completed out-of-sample and forward demo validation; protect the account with the kill switch. Never store broker credentials in the repository. A successful submission is not proof of a fill: reconcile broker positions, deals and partial fills.

## Quantum-inspired
Optional simulated annealing/QUBO-like parameter search is classical computation, not quantum computing and not a guaranteed trading edge. Disabled by default.

## Roadmap
Historical data/backtester with spread and commissions; walk-forward/Monte Carlo; calibrated ML regime model; demo execution reconciliation; optional low-cost heuristic optimization; dashboard and alerts.

Research software only; not financial advice.