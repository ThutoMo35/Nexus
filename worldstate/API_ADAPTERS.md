# NEXUS API adapters and service contracts

**Principle:** domain services depend on stable NEXUS interfaces, never directly on a vendor SDK. Each adapter is optional, independently health-checked and replaceable.

## 1. Adapter map

| Adapter | Candidate provider | Role | Decision |
|---|---|---|---|
| Engine bridge | Unreal Engine C++/Blueprint subsystem | Local gameplay and server messaging | First-party adapter |
| Traffic lab | CARLA Python API | Offline scenario generation and traffic validation | Research/dev only initially |
| Identity/social | Nakama or Epic Online Services | Accounts, friends, presence, lobbies and sessions | Run a time-boxed evaluation; select one primary authority |
| Multiplayer transport | Unreal dedicated server networking; evaluate EOS/Photon only for specific needs | Replication, matchmaking/session coordination | Do not layer duplicate transports without benchmark evidence |
| NPC intelligence | NVIDIA ACE; optional Inworld or self-hosted inference | Dialogue, speech and bounded character intent | Optional; deterministic fallback required |
| Maps/geodata | OSM-derived internal road graph; Cesium optional | Geographic reference and streaming | Licence and provider cost gate |
| Storage | PostgreSQL + object storage | Durable world/profile/asset records | First-party service |
| Cache/presence | Redis | Ephemeral state, cache and coordination | Never source of truth for currency or inventory |
| Telemetry | OpenTelemetry-compatible collector | Metrics, traces, logs | First-party abstraction |

## 2. Internal ports

### IdentityPort

- `create_guest_session()`
- `authenticate(provider_token)`
- `get_player(player_id)`
- `revoke_session(session_id)`

Never accept client-supplied player IDs as proof of identity. Validate provider tokens server-side and map provider subject IDs to an internal immutable NEXUS player ID.

### SocialPort

- `list_friends(player_id, cursor)`
- `send_friend_request(actor_id, target_id)`
- `respond_friend_request(actor_id, request_id, decision)`
- `get_presence(player_ids)`

Enforce privacy settings, block lists, rate limits and abuse controls on the server.

### SessionPort

- `create_session(region, ruleset, capacity)`
- `join_session(session_id, player_id)`
- `leave_session(session_id, player_id)`
- `find_sessions(filters)`

The session service returns a short-lived join ticket. It must not expose server credentials or allow client-selected authority.

### NPCInferencePort

- `generate_dialogue(context, policy, budget)`
- `propose_action(context, allowed_actions, budget)`
- `health()`

Output is schema-validated and treated as untrusted. Allowed actions are finite enumerations. Model output cannot set currency, inventory, mission completion, legal status, damage or player entitlements.

### TrafficSimulationPort

- `create_scenario(seed, map_id, scenario_spec)`
- `step_scenario(delta_seconds)`
- `get_actor_states()`
- `export_trajectory(format)`
- `stop_scenario()`

The CARLA adapter runs offline/isolated. It produces scenario data; it does not own live game traffic or production player state.

### WorldPersistencePort

- `load_world_snapshot(region_id, version)`
- `append_world_events(events)`
- `commit_transaction(command, expected_version)`
- `query_world_state(region_id, filters)`

Use optimistic concurrency or transactional version checks. Every write includes actor identity, command ID, event ID, schema version and idempotency key.

## 3. Canonical event envelope

```json
{
  "event_id": "uuid",
  "event_type": "TrafficIncidentReported",
  "schema_version": 1,
  "occurred_at": "2026-12-07T00:00:00Z",
  "world_id": "district-001",
  "source": "simulation.traffic",
  "correlation_id": "uuid",
  "causation_id": null,
  "seed": 18422,
  "payload": {}
}
```

Events are immutable facts. Commands express intent and can be rejected. Events are only emitted after validation and successful commit. Consumers must be idempotent and tolerate duplicate delivery.

## 4. Hybrid deployment profiles

### Local development
- Unreal Editor and browser prototype on workstation.
- CARLA as a separate local process/container where supported.
- API services via Docker Compose.
- PostgreSQL and Redis local volumes.
- Synthetic data only by default.
- No production secrets or real player data.

### Cloud staging
- Dedicated game-server and API containers.
- Managed PostgreSQL with backups and point-in-time recovery.
- Redis for ephemeral workloads.
- Object storage for approved assets, logs and scenario artefacts.
- Central telemetry, secret manager and private service network.
- Regional deployment experiments; measure latency from target player regions, including Southern Africa.

### Production
- Multi-region only when measured demand justifies it.
- Dedicated authoritative game servers, autoscaling, health-based routing and graceful drain.
- Data residency, privacy, retention, DDoS, incident response and disaster recovery review.
- Cost budgets and rate limits for hosted AI calls.
- Feature flags and kill switches for every third-party provider.

## 5. Provider-specific implementation notes

### Nakama vs EOS
- Nakama offers a self-hostable game backend and authoritative server-side match logic. Evaluate operations burden, scaling, account lifecycle, social features and security.
- EOS offers cross-platform online services such as identity, friends, presence, lobbies and sessions. Evaluate platform requirements, SDK maintenance and service availability.
- Do not make both systems authoritative for the same player identity or inventory. One owns canonical identity; adapters map other provider IDs.
- Keep NEXUS player IDs and game state provider-neutral to avoid lock-in.

### NVIDIA ACE / hosted NPC AI
- Run a provider-neutral NPC interface.
- Use ACE/local inference for eligible on-device use cases where supported by target hardware.
- Hosted inference must have per-player/per-session budgets, caching, timeouts and content-safety filters.
- If inference fails, NPC returns to authored dialogue and utility/state-machine behaviour.
- Do not send raw chat logs or personal data to providers without explicit privacy review and disclosure.

### Maps and geospatial data
- Convert approved source data into NEXUS-owned canonical road graph/tiles with provenance.
- Keep OSM attribution visible in required product surfaces and ship corresponding notices.
- Do not scrape commercial map APIs or redistribute provider tiles outside their terms.
- Generated fictional districts should be the production default; real-world maps are an optional licensed foundation.

## 6. Reliability and security requirements

- TLS in transit; encryption at rest for persistent data and secrets.
- Server-side authentication and per-operation authorisation.
- Strict request/response schemas and maximum payload sizes.
- Idempotency keys for all consequential commands.
- Rate limiting, abuse controls and replay protection.
- Provider circuit breakers, timeouts and retry budgets.
- No retries for non-idempotent operations unless idempotency is guaranteed.
- Audit trails for economy, moderation, entitlements and account changes.
- Separate dev/staging/production credentials and databases.
- Secrets never enter client binaries, logs, source control or model prompts.
- Vendor outages must not block local single-player or core simulation.

## 7. API versioning

- Prefix public APIs with `/api/v1`.
- Version event schemas independently.
- Add fields compatibly; do not silently change field meaning.
- Maintain consumer-driven contract tests for Unreal, browser prototype and backend.
- Deprecate old versions through an announced migration window.
