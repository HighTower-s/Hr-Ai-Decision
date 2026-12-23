import unicodedata

from app.schemas import AnalysisResult, CriterionScore, LLMResult, MatchLevel

POSITION = "AI & Data Solution Intern"
WEIGHTS = {"skills": 30, "knowledge": 25, "experience": 30, "tools": 15}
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
        if criterion.level == 4 and criterion.missing:
            warnings.append(f"{name}: level 4 was given but some requirements are missing")
        for text in criterion.evidence:
            if normalize(text) not in resume:
                warnings.append(f'{name}: evidence not found in resume: "{text}"')

    overall_score = sum(item.weighted_score for item in breakdown)
    return AnalysisResult(
        position=POSITION,
        overall_score=overall_score,
        match_level=get_match_level(overall_score),
        breakdown=breakdown,
        education=llm_result.education,
        strengths=llm_result.strengths,
        gaps=llm_result.gaps,
        summary=llm_result.summary,
        warnings=warnings,
    )


def get_match_level(score: float) -> MatchLevel:
    if score >= 75:
        return "strong_match"
    if score >= 50:
        return "partial_match"
    return "weak_match"


def normalize(text: str) -> str:
    # NFKC ทำให้สระอำแบบตัวเดียวกับแบบแยก 2 ตัวจาก PDF เทียบกันได้
    return "".join(unicodedata.normalize("NFKC", text).lower().split())
