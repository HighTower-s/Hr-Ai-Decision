import pytest

from app.schemas import LLMResult
from app.services.scoring import WEIGHTS, build_result, get_match_level

RESUME = "Built a chatbot with\nPython and Gemini API. ทําแชตบอตตอบลูกค้า"


def make_llm_result(evidence=(), **levels):
    criteria = {
        name: {
            "level": levels.get(name, 0),
            "reason": "เหตุผล",
            "evidence": list(evidence) if name == "skills" else [],
            "missing": [],
        }
        for name in ["skills", "knowledge", "experience", "tools", "education"]
    }
    return LLMResult(**criteria, strengths=["จุดแข็ง"], gaps=["จุดที่ขาด"], summary="สรุป")


def test_weights_add_up_to_100():
    assert sum(WEIGHTS.values()) == 100


def test_spec_example_scores_66_25():
    llm_result = make_llm_result(skills=3, knowledge=3, experience=2, tools=2, education=4)

    result = build_result(llm_result, RESUME)

    assert result.overall_score == 66.25
    assert result.match_level == "ตรงบางส่วน"
    assert [(c.criterion, c.score, c.weighted_score) for c in result.breakdown] == [
        ("skills", 75, 22.5),
        ("knowledge", 75, 18.75),
        ("experience", 50, 12.5),
        ("tools", 50, 7.5),
        ("education", 100, 5),
    ]


@pytest.mark.parametrize(
    "level, score, match_level",
    [
        (0, 0, "ยังไม่ตรง"),
        (1, 25, "ยังไม่ตรง"),
        (2, 50, "ตรงบางส่วน"),
        (3, 75, "ตรงมาก"),
        (4, 100, "ตรงมาก"),
    ],
)
def test_same_level_in_every_criterion(level, score, match_level):
    llm_result = make_llm_result(**{name: level for name in WEIGHTS})

    result = build_result(llm_result, RESUME)

    assert result.overall_score == score
    assert result.match_level == match_level


@pytest.mark.parametrize(
    "score, expected",
    [(49.99, "ยังไม่ตรง"), (50, "ตรงบางส่วน"), (74.99, "ตรงบางส่วน"), (75, "ตรงมาก")],
)
def test_match_level_boundaries(score, expected):
    assert get_match_level(score) == expected


@pytest.mark.parametrize(
    "evidence",
    [
        "Built a chatbot with Python",
        "built a CHATBOT with python",
        "ทำแชตบอต",  # สระอำแบบตัวเดียว แต่ใน RESUME เป็นแบบแยก 2 ตัวเหมือนที่ PDF ให้มา
    ],
)
def test_evidence_found_in_resume_has_no_warning(evidence):
    assert build_result(make_llm_result([evidence]), RESUME).warnings == []


def test_evidence_not_in_resume_becomes_warning():
    result = build_result(make_llm_result(["Led a team of 10"]), RESUME)

    assert result.warnings == ['skills: evidence not found in resume: "Led a team of 10"']
