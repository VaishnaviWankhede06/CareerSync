from typing import Literal
from pydantic import BaseModel, Field


class RoadmapRequest(BaseModel):
    skill: str = Field(min_length=2, max_length=100)
    current_level: Literal[
        "beginner",
        "intermediate",
        "advanced"
    ]
    goal: str = Field(min_length=10, max_length=1000)
    duration_weeks: int = Field(ge=1, le=52)
    hours_per_day: float = Field(ge=0.5, le=12)


class RoadmapWeek(BaseModel):
    week: int
    title: str
    topics: list[str]
    practical_tasks: list[str]
    project: str


class RecommendedResource(BaseModel):
    title: str
    skill: str
    level: str
    description: str
    url: str
    source: str


class PersonalizedRoadmap(BaseModel):
    skill: str
    current_level: str
    goal: str
    total_weeks: int
    roadmap: list[RoadmapWeek]
    final_project: str
    recommended_resources: list[RecommendedResource]