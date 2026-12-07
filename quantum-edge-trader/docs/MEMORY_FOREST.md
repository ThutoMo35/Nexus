# QET Brain-Inspired Memory Forest

## Table of contents
- Market structure: accumulation, distribution, trend, consolidation
- Liquidity: buy-side/sell-side sweeps, equal highs/lows, inducement
- Setups: range breakout, retest, FVG, order block, BOS, CHOCH
- Sessions: observation anchors, active windows, weekday and event behaviour
- Instruments: symbol-specific volatility, spread and execution fingerprints
- Outcomes: wins, losses, missed trades, false breaks, slippage and execution failures
- Strategy knowledge: validated rules, rejected hypotheses and model versions

## Four memory horizons
- short: working and episodic memory for current/recent market events
- long: durable knowledge consolidated after outcomes are observed
- long_short: links current events to durable historical patterns
- long_long: links historical patterns across regimes, sessions and instruments

## Cognitive lifecycle
Observe -> encode -> index -> retrieve -> compare -> decide -> record outcome -> consolidate -> associate.

SQLite is the default local store; FTS5 is enabled when available. No mandatory vector DB, GPU, cloud service or embedding model is required. The schema supports a later optional vector index behind the same retrieval API.

Memories are evidence, never trading instructions. Similarity does not prove causality. Current risk limits, spreads, news filters and live confirmation always take precedence. Backtests must use as_of timestamps to prevent look-ahead bias. Store raw broker observations separately from derived interpretations.
