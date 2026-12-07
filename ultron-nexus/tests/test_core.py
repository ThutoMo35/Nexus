from nexus.core import Capability, CapabilityRegistry, default_registry, system_health


def test_health_is_ok():
    assert system_health()["status"] == "ok"


def test_registry_tracks_capability_states():
    registry = default_registry()
    assert registry.get("cognitive-kernel").status == "implemented"
    assert registry.get("quantum-routing").status == "planned"


def test_registry_rejects_duplicates():
    registry = CapabilityRegistry()
    registry.register(Capability("sample", "sample"))
    try:
        registry.register(Capability("SAMPLE", "duplicate"))
    except ValueError:
        pass
    else:
        raise AssertionError("duplicate registration should fail")
