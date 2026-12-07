# NEXUS: WORLDSTATE — Unreal Hybrid Simulation Architecture

**Decision record:** 2026-12-07  
**Selected direction:** Unreal Engine 5 · hybrid deterministic + AI simulation · hybrid local/cloud deployment  
**Status:** Architecture baseline / proposed implementation. This directory documents a plan; it does not claim the integrations are installed or operational.

## Project boundary

NEXUS: WORLDSTATE is an original independent game. It is separate from ULTRON-JARVIS and from the ULTRON NEXUS cognitive-computing subproject. No ULTRON runtime is required by the game.

The existing browser prototype remains a supported legacy/playable vertical slice. The Unreal client is a new engine track, not a destructive replacement. Keep the browser prototype, its API contracts, assets, tests and history intact. Do not move, rename or rewrite those files as part of the Unreal migration.

## Executive architecture

1. **Unreal client:** rendering, input, animation, physics presentation, streaming and local prediction.
2. **Authoritative world services:** player identity, world events, persistence, economy, mission state and multiplayer authority.
3. **Simulation kernel:** deterministic time, event ordering, traffic rules, population aggregates and reproducible scenario seeds.
4. **NPC intelligence:** layered behaviour. Most citizens use state machines/utility scoring; only relevant nearby or story-critical characters use language models or heavier inference.
5. **Simulation laboratory:** CARLA runs as a separate process/service for traffic scenarios and dataset generation. It is not embedded into the shipping game in phase one.
6. **MCP development gateway:** permissioned development-only tools for Unreal Editor, CARLA, assets, scenarios and QA. MCP is not a runtime game dependency.
7. **Data and asset registry:** every imported dataset/model/asset carries provenance, version, licence, permitted use, attribution and approval status.

```text
                 PLAYER / GAME CLIENTS
              Unreal Engine 5 (new track)
                          |
             HTTPS / WebSocket / game net
                          |
              API EDGE + IDENTITY BOUNDARY
                          |
       +------------------+------------------+
       |                  |                  |
 World Authority     Social/LiveOps      Telemetry
       |                  |                  |
       +------------ EVENT BUS -------------+
                          |
                 WORLD SIMULATION KERNEL
          deterministic rules + scheduled ticks
                          |
       +------------------+------------------+
       |                  |                  |
 Population/Traffic   Economy/Missions   Weather/Services
       |                  |                  |
   NPC behaviour      AI dialogue       World events
       +------------------+------------------+
                          |
             PostgreSQL / Redis / Object Store
                          |
          Local CARLA lab + licensed data ingest

 DEVELOPMENT ONLY:
 AI Agent -> NEXUS MCP Gateway -> scoped tool adapters
                         |-> Unreal Editor MCP (loopback)
                         |-> CARLA scenario adapter
                         |-> asset/QA/repository adapters
```

## Core architectural rules

- **Server authority:** clients submit intent; servers validate and commit consequential state. Client-side prediction is presentation only.
- **Deterministic baseline:** traffic rules, collision outcomes, mission completion, money, rewards and eligibility are never decided by an LLM.
- **AI is advisory:** model output is a candidate action with schema validation, policy checks, timeout and deterministic fallback.
- **Simulation LOD:** high fidelity for nearby actors, aggregated statistics for distant districts, no per-NPC LLM calls for background populations.
- **Replayability:** every scenario has a seed, ruleset version, input event log and expected invariants.
- **Provider isolation:** vendor APIs sit behind interfaces. No game domain object depends directly on a vendor SDK.
- **Degraded operation:** loss of AI, telemetry, a cloud provider or external data must not stop the core local game loop.
- **Privacy by design:** do not ingest identifiable real-world trajectories or personal data into shipped citizen profiles.
- **Licensing gate:** non-commercial research datasets must not train or validate production models unless separate commercial rights are obtained.
- **MCP isolation:** editor-control MCP servers remain local development tools. Never expose an unauthenticated editor endpoint to the public internet.

## Simulation tiers

| Tier | Scope | Update strategy | AI budget |
|---|---|---|---|
| 0 — immediate | player, nearby NPCs, active vehicles, mission actors | frame/physics tick | bounded local model only for selected interactions |
| 1 — neighbourhood | nearby streets, services, active traffic | fixed simulation tick | utility AI / compact policies |
| 2 — district | distant population, business activity, traffic demand | coarse scheduled tick | aggregate statistical models |
| 3 — world | long-term economy, population trends, seasonal systems | minute/hour/day simulation steps | offline analysis, never per-agent inference |

## Key technology decisions

| Concern | Baseline choice | Rationale / caveat |
|---|---|---|
| Game engine | Unreal Engine 5 | Target high-fidelity 3D open world; pin a tested UE minor version before plugins. |
| Traffic laboratory | CARLA as external simulator | UE-based traffic/sensor simulation; separate process avoids coupling CARLA and game project build pipelines. |
| World authority | Dedicated backend service | Authoritative state and anti-cheat boundary. |
| Persistent data | PostgreSQL | Durable relational records and transactions. |
| Cache / ephemeral coordination | Redis | Presence, short-lived cache and queue primitives; persistence is not delegated to cache. |
| Multiplayer services | Evaluate Nakama and Epic Online Services (EOS) | Select one primary identity/social/session authority after a vertical-slice spike; avoid duplicate account systems. |
| NPC speech/intelligence | Provider-neutral interface; evaluate NVIDIA ACE and optional hosted services | AI must be optional and bounded by gameplay policy. |
| MCP | NEXUS gateway wrapping engine/simulator adapters | Central permission, audit and approval boundary. |
| Deployment | Local development + cloud staging/production | Keep simulation reproducible locally; move persistent shared services to cloud when required. |

## Repository layout target

This is a proposed future layout; do not create empty folders merely to imitate it. Implement incrementally when each phase has tests.

```text
Nexus/
  public/                         # existing browser prototype — preserve
  backend/                        # existing FastAPI backend — preserve
  tests/                          # existing tests — preserve
  docs/                            # existing project documentation — preserve
  worldstate/                      # this architecture package
  unreal/
    NexusWorldstate.uproject
    Config/
    Content/
    Source/
    Plugins/
  services/
    world-authority/
    simulation-kernel/
    npc-intelligence/
    adapters/
  mcp/
    gateway/
    tools/
  data/
    manifests/
    scenarios/
    licenses/
  infra/
    local/
    cloud/
  tests/
    contract/
    simulation/
    multiplayer/
    performance/
    security/
```

## Documents

- [Dataset acquisition and licence controls](DATASETS.md)
- [MCP gateway specification](MCP_GATEWAY.md)
- [API adapter contracts](API_ADAPTERS.md)
- [Implementation phases and verification plan](ROADMAP_TEST_PLAN.md)

## Delivery truth

This is an architecture and delivery plan committed on an isolated branch. It does not install Unreal Engine, download CARLA or datasets, create cloud infrastructure, connect commercial accounts, or prove runtime performance. Each capability moves from **planned** to **implemented** only after code, tests, licence review and deployment evidence exist.
