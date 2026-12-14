
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator


class JobSkill(BaseModel):
    model_config = ConfigDict(extra="forbid")

    skill: str = Field(min_length=1)

    importance: Literal[
        "required",
        "preferred"
    ]


class JobSkillExtraction(BaseModel):
    model_config = ConfigDict(extra="forbid")

    skills: list[JobSkill] = Field(
        default_factory=list
    )

class SkillAssessment(BaseModel):
    model_config = ConfigDict(extra="forbid")

    skill: str = Field(min_length=1)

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

    @field_validator("skill")
    @classmethod
    def validate_skill(cls, value: str) -> str:
        value = value.strip()

        if not value:
            raise ValueError("Skill name cannot be empty.")

        return value

    @field_validator("resume_evidence")
    @classmethod
    def validate_evidence(cls, value: str | None) -> str | None:
        if value is not None:
            value = value.strip()
            return value or None

        return None

    @model_validator(mode="after")
    def validate_skill_evidence(self):
        if self.status in ("matched", "partially_matched"):
            if not self.resume_evidence:
                raise ValueError(
                    "Resume evidence is required for matched "
                    "or partially matched skills."
                )

        return self

class SkillAssessmentBatch(BaseModel):
    model_config = ConfigDict(extra="forbid")

    skill_assessments: list[SkillAssessment] = Field(
        default_factory=list
    )

class JobMatchAnalysis(BaseModel):
    model_config = ConfigDict(extra="forbid")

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
