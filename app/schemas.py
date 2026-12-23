from pydantic import BaseModel, Field


class CriterionResult(BaseModel):
    level: int = Field(ge=0, le=4)
    reason: str
    evidence: list[str]
    missing: list[str]


class LLMResult(BaseModel):
    skills: CriterionResult
    knowledge: CriterionResult
    experience: CriterionResult
    tools: CriterionResult
    education: CriterionResult
    strengths: list[str]
    gaps: list[str]
    summary: str


class CriterionScore(BaseModel):
    criterion: str
    level: int
    score: float
    weight: int
    weighted_score: float
    reason: str
    evidence: list[str]
    missing: list[str]


class AnalysisResult(BaseModel):
    position: str
    overall_score: float
    match_level: str
    breakdown: list[CriterionScore]
    strengths: list[str]
    gaps: list[str]
    summary: str
    warnings: list[str]
