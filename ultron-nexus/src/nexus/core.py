"""Small, dependency-free runtime primitives for ULTRON NEXUS."""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any


@dataclass(frozen=True)
class Capability:
    name: str
    description: str
    status: str = "planned"
    metadata: dict[str, Any] = field(default_factory=dict)


class CapabilityRegistry:
    """Registry that distinguishes implemented, experimental and planned services."""

    def __init__(self) -> None:
        self._items: dict[str, Capability] = {}

    def register(self, capability: Capability) -> None:
        key = capability.name.strip().lower()
        if not key:
            raise ValueError("Capability name cannot be empty")
        if key in self._items:
            raise ValueError(f"Capability already registered: {key}")
        self._items[key] = capability

    def get(self, name: str) -> Capability | None:
        return self._items.get(name.strip().lower())

    def list(self) -> list[Capability]:
        return sorted(self._items.values(), key=lambda item: item.name)


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def system_health() -> dict[str, Any]:
    return {
        "service": "ultron-nexus-core",
        "status": "ok",
        "version": "0.1.0",
        "timestamp": utc_now(),
        "safety": "No privileged actions or external integrations enabled",
    }


def default_registry() -> CapabilityRegistry:
    registry = CapabilityRegistry()
    registry.register(Capability("cognitive-kernel", "Core orchestration primitives", "implemented"))
    registry.register(Capability("recommendation-intelligence", "Evidence-aware recommendation records", "implemented"))
    registry.register(Capability("knowledge-graph", "Provenance-aware graph storage adapter", "planned"))
    registry.register(Capability("swarm-computing", "Bounded multi-agent task execution", "planned"))
    registry.register(Capability("quantum-routing", "Classical and remote-QPU workload routing", "planned"))
    registry.register(Capability("device-fabric", "Permissioned device discovery and control", "planned"))
    registry.register(Capability("cyber-defence", "Defensive monitoring and containment adapters", "planned"))
    return registry
