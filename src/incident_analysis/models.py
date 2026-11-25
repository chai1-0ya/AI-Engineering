from enum import StrEnum

from pydantic import BaseModel, Field


class Severity(StrEnum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class IncidentSummary(BaseModel):
    severity: Severity

    symptoms: list[str] = Field(min_length=1)

    probable_causes: list[str] = Field(min_length=1)

    recommended_checks: list[str] = Field(min_length=1)

    confidence: float = Field(ge=0.0, le=1.0)
