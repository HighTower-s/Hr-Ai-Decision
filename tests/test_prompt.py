import pytest

from app.services.llm_service import build_system_prompt


def test_prompt_contains_thai_job_description():
    # ข้อความนี้มีเฉพาะใน jd.txt
    assert "ข้อได้เปรียบ (ไม่บังคับ)" in build_system_prompt()


def test_prompt_asks_for_thai_output():
    assert "in Thai" in build_system_prompt()


@pytest.mark.parametrize("criterion", ["skills", "knowledge", "experience", "tools"])
def test_prompt_explains_every_criterion(criterion):
    assert f"- {criterion}:" in build_system_prompt()


def test_prompt_treats_education_as_information_only():
    prompt = build_system_prompt()

    assert "each of 4 criteria" in prompt
    assert "- education:" in prompt
    assert "Education has no level" in prompt
