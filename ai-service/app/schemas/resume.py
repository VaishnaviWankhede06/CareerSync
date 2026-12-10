from pydantic import BaseModel, Field, model_validator


class ScoreBreakdown(BaseModel):
    skills_relevance: int = Field(ge=0, le=25)
    experience: int = Field(ge=0, le=25)
    projects: int = Field(ge=0, le=25)
    presentation: int = Field(ge=0, le=25)


class ResumeAnalysis(BaseModel):
    candidate_name: str | None = None
    total_experience: str | None = None

    skills: list[str] = Field(default_factory=list)
    education: list[str] = Field(default_factory=list)
    projects: list[str] = Field(default_factory=list)

    resume_score: int = Field(ge=0, le=100)
    score_breakdown: ScoreBreakdown

    strengths: list[str] = Field(default_factory=list)
    weaknesses: list[str] = Field(default_factory=list)
    improvements: list[str] = Field(default_factory=list)

    @model_validator(mode="after")
    def validate_resume_score(self):
        calculated_score = (
            self.score_breakdown.skills_relevance
            + self.score_breakdown.experience
            + self.score_breakdown.projects
            + self.score_breakdown.presentation
        )

        if self.resume_score != calculated_score:
            raise ValueError(
                "Resume score must equal the sum of score breakdown."
            )

        return self