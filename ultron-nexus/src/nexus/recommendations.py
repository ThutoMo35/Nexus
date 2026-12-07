"""NEXUS-RI: structured recommendations with explicit evidence and uncertainty."""
from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Literal


@dataclass
class Recommendation:
    title: str
    problem: str
    action: str
    domain: str
    evidence: list[str] = field(default_factory=list)
    alternatives: list[str] = field(default_factory=list)
    benefits: list[str] = field(default_factory=list)
    risks: list[str] = field(default_factory=list)
    resources: list[str] = field(default_factory=list)
    confidence: float = 0.5
    evidence_class: Literal["verified", "supported", "hypothesis"] = "hypothesis"
    success_measure: str = "Define a measurable baseline and compare after implementation"

    def __post_init__(self) -> None:
        if not self.title.strip() or not self.problem.strip() or not self.action.strip():
            raise ValueError("title, problem and action are required")
        if not 0.0 <= self.confidence <= 1.0:
            raise ValueError("confidence must be between 0 and 1")
        if self.evidence_class == "verified" and not self.evidence:
            raise ValueError("verified recommendations require evidence references")

    def to_dict(self) -> dict:
        return asdict(self)


class RecommendationEngine:
    """Creates auditable recommendation objects; it does not invent evidence."""

    def create(
        self,
        *,
        title: str,
        problem: str,
        action: str,
        domain: str = "general",
        evidence: list[str] | None = None,
        alternatives: list[str] | None = None,
        benefits: list[str] | None = None,
        risks: list[str] | None = None,
        resources: list[str] | None = None,
        confidence: float = 0.5,
        evidence_class: Literal["verified", "supported", "hypothesis"] = "hypothesis",
        success_measure: str = "Define a measurable baseline and compare after implementation",
    ) -> Recommendation:
        return Recommendation(
            title=title, problem=problem, action=action, domain=domain,
            evidence=evidence or [], alternatives=alternatives or [],
            benefits=benefits or [], risks=risks or [], resources=resources or [],
            confidence=confidence, evidence_class=evidence_class,
            success_measure=success_measure,
        )
