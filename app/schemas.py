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
