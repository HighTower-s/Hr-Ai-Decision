import unicodedata

from app.schemas import AnalysisResult, CriterionScore, LLMResult

POSITION = "AI & Data Solution Intern"
WEIGHTS = {"skills": 30, "knowledge": 25, "experience": 25, "tools": 15, "education": 5}
POINTS_PER_LEVEL = 25


def build_result(llm_result: LLMResult, resume_text: str) -> AnalysisResult:
    breakdown = []
    warnings = []
    resume = normalize(resume_text)

    for name, weight in WEIGHTS.items():
        criterion = getattr(llm_result, name)
        score = criterion.level * POINTS_PER_LEVEL
        breakdown.append(
            CriterionScore(
                criterion=name,
                level=criterion.level,
                score=score,
                weight=weight,
                weighted_score=score * weight / 100,
                reason=criterion.reason,
                evidence=criterion.evidence,
                missing=criterion.missing,
            )
        )
        for text in criterion.evidence:
            if normalize(text) not in resume:
                warnings.append(f'{name}: evidence not found in resume: "{text}"')

    overall_score = sum(item.weighted_score for item in breakdown)
    return AnalysisResult(
        position=POSITION,
        overall_score=overall_score,
        match_level=get_match_level(overall_score),
        breakdown=breakdown,
        strengths=llm_result.strengths,
        gaps=llm_result.gaps,
        summary=llm_result.summary,
        warnings=warnings,
    )


def get_match_level(score: float) -> str:
    if score >= 75:
        return "ตรงมาก"
    if score >= 50:
        return "ตรงบางส่วน"
    return "ยังไม่ตรง"


def normalize(text: str) -> str:
    # NFKC ทำให้สระอำแบบตัวเดียวกับแบบแยก 2 ตัวจาก PDF เทียบกันได้
    return "".join(unicodedata.normalize("NFKC", text).lower().split())
