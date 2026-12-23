import pytest

from app.services.llm_service import build_system_prompt


def test_prompt_contains_job_description():
    assert "n8n, SQL, Docker, Cloud" in build_system_prompt().split("<jd>")[1]


@pytest.mark.parametrize(
    "criterion", ["skills", "knowledge", "experience", "tools", "education"]
)
def test_prompt_explains_every_criterion(criterion):
    assert f"- {criterion}:" in build_system_prompt()
