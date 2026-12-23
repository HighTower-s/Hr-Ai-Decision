import json

import pytest
from pydantic import ValidationError

from app.schemas import LLMResult

CRITERIA = ["skills", "knowledge", "experience", "tools"]


@pytest.fixture
def answer():
    criterion = {
        "level": 3,
        "reason": "ใช้ Python ในโปรเจกต์จริง",
        "evidence": ["Built a chatbot with Python"],
        "missing": ["context engineering"],
    }
    return {
        **{name: dict(criterion) for name in CRITERIA},
        "education": "ปริญญาตรี วิทยาการคอมพิวเตอร์",
        "strengths": ["มีโปรเจกต์ที่ใช้ LLM"],
        "gaps": ["ไม่พบ Docker"],
        "summary": "ตรงบางส่วน",
    }


@pytest.mark.parametrize("level", [0, 4])
def test_level_within_range_is_accepted(answer, level):
    answer["skills"]["level"] = level

    result = LLMResult.model_validate_json(json.dumps(answer))

    assert result.skills.level == level


@pytest.mark.parametrize("level", [-1, 5, 2.5])
def test_level_outside_range_is_rejected(answer, level):
    answer["skills"]["level"] = level

    with pytest.raises(ValidationError):
        LLMResult.model_validate_json(json.dumps(answer))


@pytest.mark.parametrize("field", [*CRITERIA, "education", "strengths", "gaps", "summary"])
def test_missing_field_is_rejected(answer, field):
    del answer[field]

    with pytest.raises(ValidationError):
        LLMResult.model_validate_json(json.dumps(answer))


@pytest.mark.parametrize("field", ["level", "reason", "evidence", "missing"])
def test_missing_criterion_field_is_rejected(answer, field):
    del answer["skills"][field]

    with pytest.raises(ValidationError):
        LLMResult.model_validate_json(json.dumps(answer))


def test_text_that_is_not_json_is_rejected():
    with pytest.raises(ValidationError):
        LLMResult.model_validate_json("The applicant looks good")
