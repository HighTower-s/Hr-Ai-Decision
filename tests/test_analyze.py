import pymupdf
import pytest
from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)

RESUME_TEXT = "Built a chatbot with Python and Gemini API. " * 20


def make_pdf(text="", **save_options):
    doc = pymupdf.open()
    page = doc.new_page()
    page.insert_textbox(page.rect, text)
    return doc.tobytes(**save_options)


def send(content):
    # ทุกไฟล์ใช้ชื่อและชนิดเป็น PDF เพื่อพิสูจน์ว่าเราตรวจจากเนื้อไฟล์
    return client.post("/analyze", files={"file": ("resume.pdf", content, "application/pdf")})


def test_normal_pdf_returns_first_500_characters():
    response = send(make_pdf(RESUME_TEXT))

    assert response.status_code == 200
    text = response.json()["text"]
    assert text.startswith("Built a chatbot with Python")
    assert len(text) == 500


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
def test_bad_file_is_rejected(content, status, message):
    response = send(content)

    assert response.status_code == status
    assert response.json() == {"detail": message}


def test_a_few_question_marks_are_accepted():
    response = send(make_pdf(RESUME_TEXT + "Any questions? Contact me?"))

    assert response.status_code == 200
