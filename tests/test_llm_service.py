import json
from types import SimpleNamespace

import pytest

from app.schemas import LLMResult
from app.services import llm_service
from app.services.llm_service import LLMError, analyze_resume

CRITERION = {"level": 3, "reason": "เหตุผล", "evidence": ["Python"], "missing": []}
VALID_ANSWER = {
    **{name: CRITERION for name in ["skills", "knowledge", "experience", "tools"]},
    "education": "ปริญญาตรี วิทยาการคอมพิวเตอร์",
    "strengths": [],
    "gaps": [],
    "summary": "สรุป",
}


@pytest.fixture
def fake_gemini(monkeypatch):
    """แทน Gemini ด้วยตัวจำลองที่จดคำขอไว้ และตอบตามที่ test กำหนด"""
    fake = SimpleNamespace(answer=None, error=None, request=None)

    class FakeClient:
        def __init__(self, **options):
            self.models = self

        def __enter__(self):
            return self

        def __exit__(self, *args):
            pass

        def generate_content(self, **request):
            fake.request = request
            if fake.error:
                raise fake.error
            return SimpleNamespace(text=fake.answer)

    monkeypatch.setattr(llm_service.genai, "Client", FakeClient)
    return fake


def test_valid_answer_is_returned(fake_gemini):
    fake_gemini.answer = json.dumps(VALID_ANSWER)

    assert analyze_resume("resume text") == LLMResult(**VALID_ANSWER)


def test_request_contains_resume_prompt_and_schema(fake_gemini):
    fake_gemini.answer = json.dumps(VALID_ANSWER)

    analyze_resume("resume text")

    assert fake_gemini.request["contents"] == "resume text"
    config = fake_gemini.request["config"]
    assert config["system_instruction"] == llm_service.build_system_prompt()
    assert config["response_json_schema"] == LLMResult.model_json_schema()


@pytest.mark.parametrize("answer", [None, "", "not json", '{"skills": {}}'])
def test_invalid_answer_raises_llm_error(fake_gemini, answer):
    fake_gemini.answer = answer

    with pytest.raises(LLMError, match="^The LLM returned an invalid response. Please try again$"):
        analyze_resume("resume text")


def test_failed_request_hides_internal_error(fake_gemini):
    fake_gemini.error = RuntimeError("internal detail")

    with pytest.raises(LLMError, match="^The LLM request failed. Please try again$"):
        analyze_resume("resume text")
