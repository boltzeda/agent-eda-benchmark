"""Shared result types and deterministic score aggregation."""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import StrEnum
from typing import Any


class Status(StrEnum):
    PASS = "PASS"
    FAIL = "FAIL"
    UNVERIFIED = "UNVERIFIED"
    NOT_STARTED = "NOT_STARTED"
    NA = "N/A"


@dataclass
class CheckResult:
    id: str
    stage: str
    factor: str
    status: Status
    score: float | None
    reason: str
    evidence: list[str] = field(default_factory=list)
    observed: Any = None
    expected: Any = None


def status_score(status: Status) -> float | None:
    """Only an explicit N/A is excluded; every other non-pass scores zero."""
    return 1.0 if status is Status.PASS else None if status is Status.NA else 0.0
