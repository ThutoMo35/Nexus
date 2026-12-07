# Implementation phases, delivery gates and test plan

**Selected direction:** Unreal Engine 5 · hybrid simulation · hybrid deployment.  
**Delivery model:** preserve browser prototype, build Unreal as a parallel track, integrate only after contract tests pass.

## Phase 0 — repository and environment baseline

**Deliverables**
- Confirm the actual source tree and preserve all existing browser prototype files and tests.
- Pin Unreal Engine minor version, IDE/compiler, platform SDKs, CARLA release, Python version and container images.
- Create an isolated Unreal project directory and feature branch.
- Add dataset manifest schema, secrets policy and build provenance.
- Record baseline performance and current browser prototype regression results.

**Exit gate**
- Clean checkout builds the current browser/API baseline.
- Unreal blank project builds on the selected development machine.
- No untracked licensed assets or secrets.
- Browser prototype remains launchable from its original path.

## Phase 1 — Unreal vertical slice

**Deliverables**
- One small original test district, one player character, one drivable vehicle, basic pedestrian actors, one mission and one public-service interaction.
- Input, camera, collision, animation, save/load and UI.
- First-party engine bridge with a versioned HTTP/WebSocket contract to local backend.
- No AI dialogue dependency.

**Exit gate**
- Reproducible packaged development build.
- 30-minute gameplay smoke test without crash or progression corruption.
- Controller/keyboard input, collision and mission completion tests pass.
- No blocking regression in browser prototype.

## Phase 2 — deterministic world simulation

**Deliverables**
- Fixed-step simulation kernel with deterministic seed and event ordering.
- Population and traffic tiers 0–3.
- Daily schedules, traffic density, emergency dispatch, weather state and business activity.
- Scenario authoring format and replay runner.
- CARLA isolated adapter for traffic scenario comparison and synthetic scenario generation.

**Exit gate**
- Identical seed + inputs + ruleset produce identical authoritative event sequence in supported deterministic test scope.
- No impossible transitions, duplicate event application or negative inventory/currency.
- Simulation budget measured at 100, 1,000 and 10,000 abstract citizens (aggregate tiers, not full physics actors).

## Phase 3 — MCP developer gateway

**Deliverables**
- Local-only gateway with identity, tool registry, schemas, allow-list, approval flow and audit.
- Read-only inspection tools first; scoped actor spawn and scenario run later.
- Unreal MCP and CARLA adapter behind the gateway.
- QA automation tool with isolated test workspace.

**Exit gate**
- All permission, path traversal, injection, stale revision, rate limit, timeout and redaction tests pass.
- Raw Unreal MCP remains loopback-only.
- No public or production credentials reachable from gateway.

## Phase 4 — backend and multiplayer foundation

**Deliverables**
- Choose one primary identity/social/session provider after Nakama vs EOS spike.
- Authoritative world service, player profiles, session tickets, persistence, reconnect and moderation hooks.
- PostgreSQL migrations, Redis ephemeral cache and event outbox.
- Browser prototype remains independently runnable; share only stable, versioned domain contracts.

**Exit gate**
- Duplicate/replayed commands do not duplicate rewards or inventory changes.
- Reconnect restores server state.
- Client tampering cannot set authoritative position, currency, inventory or mission completion.
- Load test establishes supported concurrency target before public beta.

## Phase 5 — NPC AI and creator/world content

**Deliverables**
- Provider-neutral NPC inference interface.
- AI dialogue for selected NPCs, action allow-lists and fallback behaviour.
- Creator scene intake with malware scanning, asset licence checks, schema validation, sandbox preview and moderation.
- Model/data lineage and inference cost controls.

**Exit gate**
- Model outage falls back to deterministic behaviour.
- Prompt injection cannot grant game privileges or invoke tools.
- Every imported scene/asset has provenance and licence metadata.
- Content moderation and reporting paths verified.

## Phase 6 — cloud hardening and release candidate

**Deliverables**
- Staging and production-like environment, backups, disaster recovery, monitoring, alerting and incident runbooks.
- Regional latency/load experiments, DDoS controls, privacy review, security review and cost envelope.
- Store/platform certification planning only after stable PC build.

**Exit gate**
- Recovery exercise meets defined RPO/RTO.
- No critical/high security findings open.
- Performance targets pass on minimum supported hardware.
- All production datasets/assets/models have approved rights.
- Release checklist signed by engineering, security, QA and legal reviewers.

## Test strategy

### Unit tests
- State transitions, utility scoring, event ordering, time scaling, economy arithmetic, mission rules, access control and serialization.
- Property-based tests for bounds, invariants and malformed inputs.

### Determinism and simulation tests
- Seed replay and event-log equivalence.
- Traffic density and actor spawn limits.
- Pedestrian crossing and collision invariants.
- Vehicle acceleration, braking, grip and collision response envelopes.
- Weather transitions and visibility effects.
- Population schedule and service demand conservation.
- Long-run simulation with accelerated world clock.

### Gameplay tests
- Keyboard, mouse and gamepad.
- Movement, camera, collision, vehicle enter/exit and driving.
- Mission start/abort/complete/replay.
- UI focus, pause/resume, save/load and reconnect.
- Accessibility baseline: remappable input, readable text, colour contrast and subtitle settings.

### Integration tests
- Unreal client ↔ API contract.
- API ↔ database transaction and migration.
- Identity/session provider sandbox.
- CARLA scenario create/run/export.
- MCP gateway ↔ Unreal Editor and QA runner.
- Provider timeout, outage and invalid response fallback.

### Multiplayer and security tests
- Authority validation and anti-replay.
- Duplicate command/idempotency.
- Rate limit, abuse and moderation.
- Session disconnect/reconnect and server migration where supported.
- Client tampering and malformed packets.
- MCP path traversal, privilege escalation, prompt injection, SSRF/egress, secrets leakage and audit completeness.

### Performance tests
- Frame-time percentiles (P50/P95/P99), memory, CPU/GPU, shader compile and asset streaming.
- Simulation tick duration and queue depth.
- Network RTT, packet loss, bandwidth and server CPU per player.
- NPC inference latency and cost per interaction.
- Test at minimum, recommended and high-end hardware profiles.
- Use repeatable captures and compare against committed baselines.

## Initial quality targets (provisional, to be calibrated)

| Metric | Initial target |
|---|---|
| Packaged single-player crash-free smoke | 30 minutes, no crash |
| Core simulation tick | P95 within configured fixed-step budget |
| Gameplay frame time | 60 FPS target on agreed recommended PC; define minimum hardware separately |
| NPC inference | never blocks simulation tick; timeout and deterministic fallback |
| API write commands | idempotent; no duplicate committed effects |
| Test reproducibility | seed, build, ruleset and dataset versions captured |
| Security | no critical/high findings at release gate |

Do not claim a target is achieved until measured on named hardware/build.

## Test evidence format

Every run records:
- Git commit and build ID.
- Unreal/CARLA/toolchain versions.
- Hardware/OS/driver profile.
- Test suite and scenario IDs.
- Dataset/model/asset manifest versions.
- Seed and simulation ruleset.
- Start/end time, result, logs and performance artefacts.
- Known failures, severity, owner and linked fix commit.

## Release policy

No direct push to `main` from AI development tools. Work on a feature branch, run CI, inspect the diff, then open a pull request. The browser prototype is a regression target throughout the Unreal migration.
