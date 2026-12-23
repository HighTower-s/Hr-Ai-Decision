import pymupdf
import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.routers import resume
from app.schemas import LLMResult
from app.services.llm_service import LLMError

client = TestClient(app)

RESUME_TEXT = "Built a chatbot with Python and Gemini API. " * 20


CRITERION = {"level": 3, "reason": "เหตุผล", "evidence": ["Python"], "missing": []}
LLM_RESULT = LLMResult(
    skills=CRITERION,
    knowledge=CRITERION,
    experience=CRITERION,
    tools=CRITERION,
    education="ปริญญาตรี วิทยาการคอมพิวเตอร์",
    strengths=["จุดแข็ง"],
    gaps=["จุดที่ขาด"],
    summary="สรุป",
)


@pytest.fixture(autouse=True)
def texts_sent_to_llm(monkeypatch):
    """ทุก test ในไฟล์นี้ใช้ LLM จำลอง จะได้ไม่เรียก Gemini จริง"""
    texts = []

    def fake_analyze_resume(text):
        texts.append(text)
        return LLM_RESULT

    monkeypatch.setattr(resume, "analyze_resume", fake_analyze_resume)
    return texts


def make_pdf(text="", **save_options):
    doc = pymupdf.open()
    page = doc.new_page()
    page.insert_textbox(page.rect, text)
    return doc.tobytes(**save_options)


def send(content):
    # ทุกไฟล์ใช้ชื่อและชนิดเป็น PDF เพื่อพิสูจน์ว่าเราตรวจจากเนื้อไฟล์
    return client.post("/analyze", files={"file": ("resume.pdf", content, "application/pdf")})


def test_normal_pdf_returns_full_analysis(texts_sent_to_llm):
    response = send(make_pdf(RESUME_TEXT))

    assert response.status_code == 200
    body = response.json()
    assert body["overall_score"] == 75
    assert body["match_level"] == "strong_match"
    assert [item["criterion"] for item in body["breakdown"]] == [
        "skills",
        "knowledge",
        "experience",
        "tools",
    ]
    assert body["education"] == "ปริญญาตรี วิทยาการคอมพิวเตอร์"
    assert body["summary"] == "สรุป"
    assert body["warnings"] == []
    # PDF ขึ้นบรรทัดใหม่กลางประโยค จึงรวมช่องว่างก่อนเทียบ
    assert " ".join(texts_sent_to_llm[0].split()) == RESUME_TEXT.strip()


def test_llm_error_returns_502(monkeypatch):
    def failing_analyze_resume(text):
        raise LLMError("The LLM request failed. Please try again")

    monkeypatch.setattr(resume, "analyze_resume", failing_analyze_resume)

    response = send(make_pdf(RESUME_TEXT))

    assert response.status_code == 502
    assert response.json() == {"detail": "The LLM request failed. Please try again"}


LOCKED_PDF = make_pdf(
    RESUME_TEXT, encryption=pymupdf.PDF_ENCRYPT_AES_256, user_pw="test", owner_pw="test"
)


@pytest.mark.parametrize(
    "content, status, message",
    [
        (b"just a text file", 400, "Only PDF files are supported"),
        (b"%PDF-", 422, "The PDF could not be opened. It may be damaged"),
        (LOCKED_PDF, 422, "The PDF is password-protected. Please unlock it and try again"),
        (
            make_pdf(),
            422,
            "No readable text found. The PDF may be a scan. Please send a PDF with selectable text",
        ),
        (
            make_pdf("Resume ??????? Python " * 20),
            422,
            "No readable text found. The PDF may be a scan. Please send a PDF with selectable text",
        ),
    ],
    ids=["fake-pdf", "damaged", "password", "no-text", "garbled"],
)
def test_bad_file_is_rejected(content, status, message, texts_sent_to_llm):
    response = send(content)

    assert response.status_code == status
    assert response.json() == {"detail": message}
    assert texts_sent_to_llm == []


def test_a_few_question_marks_are_accepted():
    response = send(make_pdf(RESUME_TEXT + "Any questions? Contact me?"))

    assert response.status_code == 200
