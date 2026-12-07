# NEXUS Developer MCP Gateway — Specification

**Status:** proposed development-only service. Not a production game API.

## 1. Purpose and boundary

The gateway gives approved coding agents controlled access to Unreal Editor, CARLA scenarios, asset metadata and QA workflows. It does not control live player sessions, money, wallets, account entitlements or production infrastructure.

MCP is a developer productivity interface, not the game runtime protocol. Game clients communicate through versioned HTTPS/WebSocket/game-network APIs.

## 2. Security posture

Unreal MCP is documented by Epic as experimental. Epic's current documentation states that the in-editor server is local-only by default, has no authentication layer, and executes tool calls serially on the game thread. Therefore:

- Bind the editor MCP endpoint to loopback only.
- Do not port-forward it, expose it on a public interface, or place it directly behind a public reverse proxy.
- Put NEXUS Gateway in front of it; gateway authenticates the agent, authorises each tool and validates arguments.
- Use per-project allow-lists and explicit tool scopes.
- Require human approval for destructive edits, asset deletion, plugin changes, package/build/release operations and source-control writes.
- Store secrets in OS secret storage or environment injection; never in MCP arguments, logs or repository files.
- Record actor, tool, arguments hash, approval, result, duration and correlation ID in audit logs. Redact secrets and personal data.
- Default to read-only. Write tools require short-lived scoped grants.
- Run in a disposable development workspace with backups and source control.
- Rate-limit and serialise Unreal editor actions; avoid overlapping editor calls.
- Disable the gateway when not actively developing.

Official reference: https://dev.epicgames.com/documentation/unreal-engine/unreal-mcp-in-unreal-editor

## 3. Deployment topology

```text
Agent / IDE
    | MCP (stdio or authenticated local stream)
    v
NEXUS MCP Gateway (127.0.0.1; dev profile)
    |-- identity + project allow-list
    |-- JSON schema validation
    |-- policy engine / approval queue
    |-- rate limiter / serial tool queue
    |-- audit and redaction
    |
    +--> Unreal Editor MCP (127.0.0.1 only)
    +--> CARLA adapter (local RPC / Python API)
    +--> Asset catalogue (read/write by scope)
    +--> QA runner (sandboxed process)
    +--> GitHub adapter (branch-scoped; PR only)
```

For a remote developer, use a private VPN/zero-trust tunnel to a developer workstation or a secured gateway host. Do not expose the raw Unreal MCP endpoint.

## 4. Server modules

- **MCP transport:** protocol handshake, capabilities, session lifecycle, cancellation and structured errors.
- **Identity:** developer/agent identity, project binding and short-lived tokens.
- **Policy:** allow/deny/approval decisions by tool, environment, resource and argument.
- **Tool registry:** versioned tool schemas, descriptions, risk class and timeout.
- **Adapters:** Unreal, CARLA, assets, QA, repository and telemetry.
- **Audit:** append-only event log with redaction and correlation IDs.
- **Health:** dependency health and degraded-mode status.

## 5. Tool catalogue and contracts

All tools accept a `project_id`, `request_id`, and `expected_project_revision` where applicable. Every write tool is idempotent where possible and must reject stale project revisions.

| Tool | Permission | Risk | Contract summary |
|---|---|---|---|
| `worldstate.project.inspect` | read | low | Return project version, engine version, enabled plugins and module inventory. |
| `worldstate.scene.snapshot` | read | low | Return level/actor summary, not raw arbitrary filesystem paths. |
| `worldstate.actor.query` | read | low | Query actor class, tags, transform and component metadata. |
| `worldstate.actor.spawn` | write | medium | Spawn only allow-listed class, named level and validated transform. |
| `worldstate.asset.search` | read | low | Search approved catalogue by tags, licence and asset type. |
| `worldstate.asset.import` | write | high | Import from approved staging bucket; require licence manifest and human approval. |
| `worldstate.carla.scenario.create` | write | medium | Create scenario from validated template, seed and bounded actor count. |
| `worldstate.carla.scenario.run` | execute | medium | Run time-bounded scenario in isolated simulator; enforce CPU/GPU/time limits. |
| `worldstate.qa.run_suite` | execute | medium | Run allow-listed test suites and return structured result artefacts. |
| `worldstate.build.package` | execute | high | Build only in disposable workspace; human approval required. |
| `worldstate.git.diff` | read | low | Return scoped diff and changed-file summary. |
| `worldstate.git.propose_change` | write | high | Create branch/commit/PR only; never push directly to protected main. |

### Example input — actor spawn

```json
{
  "project_id": "nexus-worldstate",
  "request_id": "uuid",
  "expected_project_revision": "git-sha-or-editor-revision",
  "class_path": "/Game/World/Actors/BP_Citizen",
  "level": "L_TestDistrict",
  "transform": {
    "location_cm": [1200, 800, 0],
    "rotation_deg": [0, 90, 0],
    "scale": [1, 1, 1]
  },
  "tags": ["QA", "Citizen"]
}
```

### Standard result envelope

```json
{
  "request_id": "same-uuid",
  "status": "ok|rejected|needs_approval|failed|timeout",
  "tool_version": "1.0.0",
  "project_revision": "git-sha-or-editor-revision",
  "result": {},
  "warnings": [],
  "error": null,
  "duration_ms": 0
}
```

Errors must be structured: `INVALID_ARGUMENT`, `PERMISSION_DENIED`, `APPROVAL_REQUIRED`, `STALE_REVISION`, `DEPENDENCY_UNAVAILABLE`, `TIMEOUT`, `INTERNAL_ERROR`. Do not return stack traces or secrets to the agent.

## 6. Policy matrix

| Operation | Default | Approval |
|---|---|---|
| Inspect project, query actors, list assets | allow | no |
| Spawn/delete actors in test map | deny until scoped grant | optional by workspace |
| Import asset | deny | yes; manifest required |
| Edit source/Blueprint | branch/workspace only | scoped grant |
| Run QA | allow-listed suites | no |
| Build/package | deny | yes |
| Publish/release | deny | separate human-operated release process |
| Access player accounts, payments, wallets or production DB | deny | never via developer MCP |

## 7. Operational requirements

- JSON Schema for every tool and contract tests against malformed inputs.
- Tool execution timeout, cancellation and concurrency limits.
- Process isolation for shell/build/QA operations; no arbitrary shell tool.
- File path allow-list; canonicalise paths and reject traversal/symlink escapes.
- Egress allow-list for external adapters; no arbitrary URL fetch tool.
- Audit retention and local log rotation.
- Health check for editor and CARLA dependencies.
- MCP protocol version pinned and tested; negotiate capabilities at session start.
- No direct model access to credentials, production data or arbitrary network sockets.

## 8. Acceptance criteria

Gateway is ready for internal use only after authentication, policy tests, audit redaction, path traversal tests, stale-revision tests, replay/idempotency tests, editor disconnect/reconnect tests, tool timeout tests and a penetration review. The raw Unreal Editor MCP server must remain loopback-only.
