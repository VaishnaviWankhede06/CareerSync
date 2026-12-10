from typing import Literal
from pydantic import BaseModel, Field


class SkillAssessment(BaseModel):
    skill: str

    status: Literal[
        "matched",
        "partially_matched",
        "missing"
    ]

    importance: Literal[
        "required",
        "preferred"
    ]

    resume_evidence: str | None = None


class JobMatchAnalysis(BaseModel):

    skill_assessments: list[SkillAssessment] = Field(
        default_factory=list
    )

    overall_fit_summary: str

    strengths: list[str] = Field(
        default_factory=list
    )

    skill_gaps: list[str] = Field(
        default_factory=list
    )

    recommendations: list[str] = Field(
        default_factory=list
    )