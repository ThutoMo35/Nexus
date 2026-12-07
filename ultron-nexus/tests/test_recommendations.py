import pytest

from nexus.recommendations import RecommendationEngine


def test_recommendation_has_audit_fields():
    item = RecommendationEngine().create(
        title="Improve test speed", problem="CI is slow", action="Profile slow tests",
        evidence=["ci-run-123"], evidence_class="verified", confidence=0.9,
    )
    assert item.to_dict()["evidence"] == ["ci-run-123"]
    assert item.confidence == 0.9


def test_verified_requires_evidence():
    with pytest.raises(ValueError):
        RecommendationEngine().create(
            title="Claim", problem="Problem", action="Act", evidence_class="verified"
        )


def test_confidence_range_is_enforced():
    with pytest.raises(ValueError):
        RecommendationEngine().create(
            title="Claim", problem="Problem", action="Act", confidence=1.1
        )
